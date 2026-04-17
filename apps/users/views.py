from django_ratelimit.core import is_ratelimited
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.users.audit import log_action
from apps.users.models import AuditLog, User
from apps.users.permissions import IsAdmin
from apps.users.serializers import (
    AuditLogSerializer,
    CustomTokenObtainPairSerializer,
    UserCreateSerializer,
    UserSerializer,
    UserUpdateSerializer,
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        if self.action in ('update', 'partial_update'):
            return UserUpdateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ('retrieve', 'partial_update', 'change_password'):
            return [IsAuthenticated()]
        return [IsAdmin()]

    def perform_create(self, serializer):
        user = serializer.save()
        log_action(self.request.user, 'create', 'User', user.id, self.request)

    def perform_update(self, serializer):
        user = serializer.save()
        log_action(self.request.user, 'update', 'User', user.id, self.request)

    @action(detail=False, methods=['post'],
            url_path='change-password',
            permission_classes=[IsAuthenticated])
    def change_password(self, request):
        user = request.user
        current = request.data.get('current_password')
        new_pwd = request.data.get('new_password')

        if not user.check_password(current):
            return Response(
                {'error': 'Mot de passe actuel incorrect'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not new_pwd or len(new_pwd) < 6:
            return Response(
                {'error': 'Minimum 6 caractères'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_pwd)
        user.save()

        log_action(
            user, 'update', 'User', user.id,
            request,
            details={'action': 'change_password'}
        )

        return Response(
            {'message': 'Mot de passe modifié avec succès'},
            status=status.HTTP_200_OK
        )


class AuditLogPagination(PageNumberPagination):
    page_size = 50


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related('user').all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdmin]
    pagination_class = AuditLogPagination

    def get_queryset(self):
        qs = super().get_queryset()
        user_id = self.request.query_params.get('user_id')
        action = self.request.query_params.get('action')
        entity_type = self.request.query_params.get('entity_type')
        if user_id:
            qs = qs.filter(user_id=user_id)
        if action:
            qs = qs.filter(action=action)
        if entity_type:
            qs = qs.filter(entity_type=entity_type)
        return qs


class RateLimitedTokenObtainPairView(TokenObtainPairView):
    """
    Login avec rate limiting :
    - Max 5 tentatives par minute par IP
    - Max 10 tentatives par heure par email
    """

    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        limited_ip = is_ratelimited(
            request=request,
            fn=self.post,
            key='ip',
            rate='5/m',
            method='POST',
            increment=True,
        )

        limited_email = is_ratelimited(
            request=request,
            fn=self.post,
            key=lambda group, req: req.data.get('email', ''),
            rate='10/h',
            method='POST',
            increment=True,
        )

        if limited_ip or limited_email:
            return Response(
                {
                    'error': 'Trop de tentatives de connexion. '
                    'Réessayez dans quelques minutes.'
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        return super().post(request, *args, **kwargs)
