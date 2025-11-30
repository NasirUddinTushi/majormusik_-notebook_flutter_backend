from rest_framework.views import APIView
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404

from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from .models import StaticPage, FAQ, Ticket, TicketMessage
from .serializers import StaticPageSerializer, FAQSerializer, TicketSerializer, TicketMessageSerializer

# ---------- StaticPage ----------
class StaticPageAPIView(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request):
        pages = StaticPage.objects.all()
        serializer = StaticPageSerializer(pages, many=True)
        response = {
            "success": True,
            "message": "Static pages retrieved successfully",
            "data": serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)


class StaticPageDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_object(self, pk):
        return get_object_or_404(StaticPage, pk=pk)

    def get(self, request, pk):
        page = self.get_object(pk)
        serializer = StaticPageSerializer(page)
        response = {
            "success": True,
            "message": "Static page retrieved",
            "data": serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)

    def put(self, request, pk):
        page = self.get_object(pk)
        serializer = StaticPageSerializer(page, data=request.data)
        if serializer.is_valid():
            serializer.save()
            response = {
                "success": True,
                "message": "Static page updated",
                "data": serializer.data
            }
            return Response(response, status=status.HTTP_200_OK)
        raise ValidationError(serializer.errors)

    def delete(self, request, pk):
        page = self.get_object(pk)
        page.delete()
        response = {
            "success": True,
            "message": "Static page deleted",
        }
        return Response(response, status=status.HTTP_204_NO_CONTENT)
    


# ---------- FAQ ----------
class FAQAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        faqs = FAQ.objects.all()
        serializer = FAQSerializer(faqs, many=True)
        response = {
            "success": True,
            "message": "FAQs retrieved successfully",
            "data": serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)


class FAQDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_object(self, pk):
        return get_object_or_404(FAQ, pk=pk)

    def get(self, request, pk):
        faq = self.get_object(pk)
        serializer = FAQSerializer(faq)
        response = {
            "success": True,
            "message": "FAQ retrieved",
            "data": serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)

    def put(self, request, pk):
        faq = self.get_object(pk)
        serializer = FAQSerializer(faq, data=request.data)
        if serializer.is_valid():
            serializer.save()
            response = {
                "success": True,
                "message": "FAQ updated",
                "data": serializer.data
            }
            return Response(response, status=status.HTTP_200_OK)
        raise ValidationError(serializer.errors)

    def delete(self, request, pk):
        faq = self.get_object(pk)
        faq.delete()
        response = {
            "success": True,
            "message": "FAQ deleted",
        }
        return Response(response, status=status.HTTP_204_NO_CONTENT)


# ---------- Ticket ----------
class TicketAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        tickets = Ticket.objects.filter(user=request.user)
        serializer = TicketSerializer(tickets, many=True)
        response = {
            "success": True,
            "message": "Tickets retrieved successfully",
            "data": serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = TicketSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            response = {
                "success": True,
                "message": "Ticket created successfully",
                "data": serializer.data
            }
            return Response(response, status=status.HTTP_201_CREATED)
        raise ValidationError(serializer.errors)


class TicketDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        return get_object_or_404(Ticket, pk=pk, user=user)

    def get(self, request, pk):
        ticket = self.get_object(pk, request.user)
        serializer = TicketSerializer(ticket)
        response = {
            "success": True,
            "message": "Ticket retrieved",
            "data": serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)
    

    def put(self, request, pk):
        ticket = self.get_object(pk, request.user)
        serializer = TicketSerializer(ticket, data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            response = {
                "success": True,
                "message": "Ticket updated",
                "data": serializer.data
            }
            return Response(response, status=status.HTTP_200_OK)
        raise ValidationError(serializer.errors)

    def delete(self, request, pk):
        ticket = self.get_object(pk, request.user)
        ticket.delete()
        response = {
            "success": True,
            "message": "Ticket deleted",
        }
        return Response(response, status=status.HTTP_204_NO_CONTENT)


# ---------- TicketMessage ----------
class TicketMessageAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        messages = TicketMessage.objects.filter(sender=request.user)
        serializer = TicketMessageSerializer(messages, many=True)
        response = {
            "success": True,
            "message": "Messages retrieved successfully",
            "data": serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = TicketMessageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(sender=request.user)
            response = {
                "success": True,
                "message": "Message sent successfully",
                "data": serializer.data
            }
            return Response(response, status=status.HTTP_201_CREATED)
        raise ValidationError(serializer.errors)


class TicketMessageDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        return get_object_or_404(TicketMessage, pk=pk, sender=user)

    def get(self, request, pk):
        message = self.get_object(pk, request.user)
        serializer = TicketMessageSerializer(message)
        response = {
            "success": True,
            "message": "Message retrieved",
            "data": serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)

    def put(self, request, pk):
        message = self.get_object(pk, request.user)
        serializer = TicketMessageSerializer(message, data=request.data)
        if serializer.is_valid():
            serializer.save(sender=request.user)
            response = {
                "success": True,
                "message": "Message updated",
                "data": serializer.data
            }
            return Response(response, status=status.HTTP_200_OK)
        raise ValidationError(serializer.errors)

    def delete(self, request, pk):
        message = self.get_object(pk, request.user)
        message.delete()
        response = {
            "success": True,
            "message": "Message deleted",
        }
        return Response(response, status=status.HTTP_204_NO_CONTENT)
