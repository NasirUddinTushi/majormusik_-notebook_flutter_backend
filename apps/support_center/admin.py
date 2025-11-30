from unfold.admin import ModelAdmin
from django.apps import apps
from django.utils.html import format_html

def register_admin():
    from project.admin_site import custom_admin_site

    StaticPage = apps.get_model("support_center", "StaticPage")
    FAQ = apps.get_model("support_center", "FAQ")
    Ticket = apps.get_model("support_center", "Ticket")
    TicketMessage = apps.get_model("support_center", "TicketMessage")

    class StaticPageAdmin(ModelAdmin):
        list_display = ['page_name']
        search_fields = ['page_name']

    class FAQAdmin(ModelAdmin):
        list_display = ['question']
        search_fields = ['question']

    class TicketAdmin(ModelAdmin):
        list_display = ['subject', 'user', 'issue_type', 'colored_status', 'created_at']
        search_fields = ['subject', 'description', 'user__email']
        list_filter = ['status', 'issue_type', 'created_at']
        date_hierarchy = 'created_at'
        ordering = ('-created_at',)
        list_per_page = 25

        def colored_status(self, obj):
            color_map = {
                'Pending': '#f97316',       # orange
                'In Progress': '#3b82f6',   # blue
                'Resolved': '#22c55e',      # green
                'Closed': '#64748b',        # slate
            }
            color = color_map.get(obj.status, '#e5e7eb')
            return format_html(
                "<span style='padding:3px 8px;border-radius:999px;font-size:12px;"
                "background:rgba(15,23,42,0.8);color:{};border:1px solid {};'>"
                "{}</span>",
                color, color, obj.status
            )
        colored_status.short_description = "Status"

    class TicketMessageAdmin(ModelAdmin):
        list_display = ['ticket', 'get_sender_email', 'created_at']
        search_fields = ['message', 'sender__email', 'ticket__subject']
        ordering = ('-created_at',)

        def get_sender_email(self, obj):
            return obj.sender.email

    custom_admin_site.register(StaticPage, StaticPageAdmin)
    custom_admin_site.register(FAQ, FAQAdmin)
    custom_admin_site.register(Ticket, TicketAdmin)
    custom_admin_site.register(TicketMessage, TicketMessageAdmin)
