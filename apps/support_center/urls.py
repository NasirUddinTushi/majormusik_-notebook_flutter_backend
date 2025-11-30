from django.urls import path

from .views import (
    StaticPageAPIView, StaticPageDetailAPIView,
    FAQAPIView, FAQDetailAPIView,
    TicketAPIView, TicketDetailAPIView,
    TicketMessageAPIView, TicketMessageDetailAPIView,
)

urlpatterns = [
    path('static-pages/', StaticPageAPIView.as_view()),
    path('static-pages/<int:pk>/', StaticPageDetailAPIView.as_view()),

    path('faqs/', FAQAPIView.as_view()),
    path('faqs/<int:pk>/', FAQDetailAPIView.as_view()),

    path('tickets/', TicketAPIView.as_view()),
    path('tickets/<int:pk>/', TicketDetailAPIView.as_view()),

    path('ticket-messages/', TicketMessageAPIView.as_view()),
    path('ticket-messages/<int:pk>/', TicketMessageDetailAPIView.as_view()),
]
