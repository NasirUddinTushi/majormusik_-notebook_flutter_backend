from rest_framework import serializers
from .models import StaticPage, FAQ, Ticket, TicketMessage


# Static Page
class StaticPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaticPage
        fields = '__all__'
        read_only_fields = ['id']


# FAQ
class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = '__all__'
        read_only_fields = ['id']


# Ticket Message
class TicketMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.ReadOnlyField(source='sender.username')

    class Meta:
        model = TicketMessage
        fields = ['id', 'ticket', 'sender', 'sender_name', 'message', 'created_at']
        read_only_fields = ['id', 'sender', 'created_at']


# Ticket with nested messages
class TicketSerializer(serializers.ModelSerializer):
    messages = TicketMessageSerializer(many=True, read_only=True)

    class Meta:
        model = Ticket
        fields = [
            'id',
            'user',
            'issue_type',
            'subject',
            'description',
            'status',
            'created_at',
            'messages'
        ]
        read_only_fields = ['id', 'user', 'status', 'created_at']

