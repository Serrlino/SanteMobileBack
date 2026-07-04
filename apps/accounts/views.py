from rest_framework import generics, viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Workspace
from .permissions import IsSuperAdmin, IsAdminOrSuperAdmin
from .serializers import (
    CustomTokenSerializer, RegisterSerializer, MeSerializer,
    WorkspaceSerializer, CreateUserSerializer, UserPublicSerializer
)


class LoginView(TokenObtainPairView):
    """POST /api/auth/login/ — access + refresh + données utilisateur."""
    serializer_class = CustomTokenSerializer


class RefreshView(TokenRefreshView):
    """POST /api/auth/refresh/ — renouvelle l'access token."""
    pass


class LogoutView(APIView):
    """POST /api/auth/logout/ — blackliste le refresh token."""
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        try:
            RefreshToken(request.data["refresh"]).blacklist()
            return Response(status=status.HTTP_205_RESET_CONTENT)
        except KeyError:
            return Response({"detail": "Le champ 'refresh' est requis."}, status=400)
        except Exception:
            return Response({"detail": "Token invalide."}, status=400)


class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register/ — inscription publique (patient uniquement)."""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        s = self.get_serializer(data=request.data)
        s.is_valid(raise_exception=True)
        user = s.save()
        tokens = CustomTokenSerializer.get_token(user)
        return Response({
            "access": str(tokens.access_token),
            "refresh": str(tokens),
            "user": MeSerializer(user).data,
        }, status=status.HTTP_201_CREATED)


class MeView(APIView):
    """GET /api/auth/me/"""
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        return Response(MeSerializer(request.user).data)


class WorkspaceViewSet(viewsets.ModelViewSet):
    queryset = Workspace.objects.all().order_by("name")
    serializer_class = WorkspaceSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        if self.action in ("update", "partial_update"):
            return [IsAdminOrSuperAdmin()]   # admin peut éditer le sien
        return [IsSuperAdmin()]              # create/destroy = superadmin seulement

    def partial_update(self, request, *args, **kwargs):
        # Un admin ne peut modifier QUE son propre workspace
        if request.user.primary_role == "admin":
            own_ws_id = getattr(request.user.admin_profile, "workspace_id", None)
            if str(own_ws_id) != kwargs.get("pk"):
                from rest_framework.response import Response
                return Response({"detail": "Vous ne pouvez modifier que votre propre espace."}, status=403)
        return super().partial_update(request, *args, **kwargs)


class UserViewSet(viewsets.ModelViewSet):
    """Gestion des comptes professionnels par l'admin du workspace."""
    queryset = User.objects.select_related(
        "doctor_profile","patient_profile","admin_profile","accountant_profile"
    ).all().order_by("last_name","first_name")
    permission_classes = [IsAdminOrSuperAdmin]

    def get_serializer_class(self):
        if self.action == "create": return CreateUserSerializer
        return UserPublicSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        role = self.request.query_params.get("role")
        workspace = self.request.query_params.get("workspace")
        if role == "medecin": qs = qs.filter(doctor_profile__isnull=False)
        elif role == "patient": qs = qs.filter(patient_profile__isnull=False)
        elif role == "comptable": qs = qs.filter(accountant_profile__isnull=False)
        elif role == "admin": qs = qs.filter(admin_profile__isnull=False)
        if workspace: qs = qs.filter(doctor_profile__workspace_id=workspace)
        return qs