from rest_framework import viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

import requests

from .models import Task, Reminder
from .serializers import TaskSerializer, ReminderSerializer


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all().order_by('-created_at')
    serializer_class = TaskSerializer

    @action(detail=True, methods=['patch'])
    def done(self, request, pk=None):
        task = self.get_object()
        task.status = 'zrobione'
        task.save()

        serializer = self.get_serializer(task)
        return Response(serializer.data)


class ReminderViewSet(viewsets.ModelViewSet):
    queryset = Reminder.objects.all().order_by('reminder_datetime')
    serializer_class = ReminderSerializer


@api_view(['POST'])
def ai_fallback(request):

    message = request.data.get('message', '')
    style = request.data.get('style', 'nieformalny')

    try:
        response = requests.post(
            'http://127.0.0.1:7000/ai-fallback',
            json={
                'message': message,
                'style': style
            }
        )

        return Response(response.json())

    except Exception as e:
        return Response(
            {
                'answer': f'Błąd połączenia z AI: {str(e)}'
            },
            status=500
        )