from datetime import timedelta
from django.utils import timezone
from django.template.response import TemplateResponse
from django.db.models import Count
from unfold.sites import UnfoldAdminSite


class JournyaAdminSite(UnfoldAdminSite):
    site_header = "Journya Dashboard"
    site_title = "Journya Admin"
    index_title = "Overview"

    def index(self, request, extra_context=None):
        from apps.accounts.models import CustomUser
        from apps.journal.models import Journal, Mood
        from apps.support_center.models import Ticket

        today = timezone.now().date()

        # KPI Statistics
        stats = {
            "total_users": CustomUser.objects.count(),
            "active_users": CustomUser.objects.filter(is_active=True).count(),
            "total_journals": Journal.objects.count(),
            "journals_today": Journal.objects.filter(created_at__date=today).count(),
            "total_tickets": Ticket.objects.count(),
            "pending_tickets": Ticket.objects.filter(status="Pending").count(),
            "in_progress_tickets": Ticket.objects.filter(status="In Progress").count(),
            "resolved_tickets": Ticket.objects.filter(status="Resolved").count(),
            "closed_tickets": Ticket.objects.filter(status="Closed").count(),
        }

        # Mood distribution
        mood_qs = Mood.objects.annotate(total=Count("journal")).values("name", "total")
        mood_labels = [m["name"] for m in mood_qs]
        mood_values = [m["total"] for m in mood_qs]

        # Journals last 7 days
        days_labels, journal_counts = [], []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            days_labels.append(day.strftime("%d %b"))
            journal_counts.append(Journal.objects.filter(created_at__date=day).count())

        # New users last 7 days
        user_days, user_growth = [], []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            user_days.append(day.strftime("%d %b"))
            user_growth.append(CustomUser.objects.filter(date_joined__date=day).count())

        # Tickets last 7 days
        ticket_days, ticket_counts = [], []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            ticket_days.append(day.strftime("%d %b"))
            ticket_counts.append(Ticket.objects.filter(created_at__date=day).count())

        # Tickets by status
        status_qs = (
            Ticket.objects
            .values("status")
            .annotate(total=Count("id"))
            .order_by("status")
        )
        ticket_status_labels = [s["status"] for s in status_qs]
        ticket_status_values = [s["total"] for s in status_qs]

        context = {
            **self.each_context(request),
            "stats": stats,
            "mood_labels": mood_labels,
            "mood_values": mood_values,
            "days_labels": days_labels,
            "journal_counts": journal_counts,
            "user_days": user_days,
            "user_growth": user_growth,

            # Ticket charts
            "ticket_days": ticket_days,
            "ticket_counts": ticket_counts,
            "ticket_status_labels": ticket_status_labels,
            "ticket_status_values": ticket_status_values,
        }

        return TemplateResponse(request, "admin/index.html", context)


# IMPORTANT
custom_admin_site = JournyaAdminSite(name="journya_admin")
