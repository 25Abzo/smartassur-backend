from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.clients.models import Client
from apps.clients.serializers import ClientCreateSerializer, ClientSerializer
from apps.users.permissions import IsAdmin, IsAdminOrAgent, IsAdminOrDirection


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.select_related('user').all()
    serializer_class = ClientSerializer

    def create(self, request, *args, **kwargs):
        serializer = ClientCreateSerializer(
            data=request.data,
            context={'request': request},
        )
        serializer.is_valid(raise_exception=True)
        client = serializer.save()
        response_serializer = ClientSerializer(
            client,
            context={'request': request},
        )
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAdminOrAgent() | IsAdminOrDirection()]
        if self.action in ('create', 'update', 'partial_update'):
            return [IsAdminOrAgent()]
        if self.action == 'destroy':
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'client':
            qs = qs.filter(user=self.request.user)
        return qs
