from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

UNFOLD = {
    "SITE_TITLE": "Journya Admin",
    "SITE_HEADER": "Journya Dashboard",
    "SITE_SUBHEADER": "Welcome, Admin 👋",
    "SHOW_BACK_BUTTON": True,

    "LOGO": {
        "url": "/media/avatars/journya-logo.png",
        "alt": "Journya Logo",
        "width": 36,
        "height": 36,
    },

    "FAVICON": {
        "light": "/media/avatars/journya-logo.png",
        "dark": "/media/avatars/majormusik-logo.png",
    },

    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,

        "navigation": [

            # ---------------------------
            # ⭐ PREMIUM DASHBOARD MENU
            # ---------------------------
            {
                "title": _("Dashboard"),
                "collapsible": False,
                "items": [
                    {
                        "title": _("Overview"),
                        "icon": "dashboard",
                        "link": "/admin/",   
                        "template": "admin/theme_switch.html",
                    },
                ],
            },

            # ---------------------------
            # ACCOUNTS
            # ---------------------------
            {
                "title": _("Accounts"),
                "collapsible": False,
                "items": [
                    {
                        "title": _("Users"),
                        "icon": "people",
                        "link": reverse_lazy("journya_admin:accounts_customuser_changelist"),
                    },
                ],
            },

            # ---------------------------
            # SUPPORT CENTER
            # ---------------------------
            {
                "title": _("Support & Queries"),
                "collapsible": False,
                "items": [
                    {
                        "title": _("FAQs"),
                        "icon": "help",
                        "link": reverse_lazy("journya_admin:support_center_faq_changelist"),
                    },
                    {
                        "title": _("Tickets"),
                        "icon": "confirmation_number",
                        "link": reverse_lazy("journya_admin:support_center_ticket_changelist"),
                    },
                    {
                        "title": _("Ticket Messages"),
                        "icon": "chat",
                        "link": reverse_lazy("journya_admin:support_center_ticketmessage_changelist"),
                    },
                    {
                        "title": _("Static Pages"),
                        "icon": "description",
                        "link": reverse_lazy("journya_admin:support_center_staticpage_changelist"),
                    },
                ],
            },

            # ---------------------------
            # JOURNAL
            # ---------------------------
            {
                "title": _("Journal"),
                "collapsible": False,
                "items": [
                    {
                        "title": _("Journals"),
                        "icon": "book",
                        "link": reverse_lazy("journya_admin:journal_journal_changelist"),
                    },
                    {
                        "title": _("Journal Documents"),
                        "icon": "attach_file",
                        "link": reverse_lazy("journya_admin:journal_journaldocument_changelist"),
                    },
                    {
                        "title": _("Journal Images"),
                        "icon": "image",
                        "link": reverse_lazy("journya_admin:journal_journalimage_changelist"),
                    },
                    {
                        "title": _("Moods"),
                        "icon": "mood",
                        "link": reverse_lazy("journya_admin:journal_mood_changelist"),
                    },
                    {
                        "title": _("Tags"),
                        "icon": "label",
                        "link": reverse_lazy("journya_admin:journal_tags_changelist"),
                    },
                    {
                        "title": _("Bookmarks"),
                        "icon": "bookmark",
                        "link": reverse_lazy("journya_admin:journal_bookmark_changelist"),
                    },
                    {
                        "title": _("Daily Quotes"),
                        "icon": "format_quote",
                        "link": reverse_lazy("journya_admin:journal_dailyquote_changelist"),
                    },
                ],
            },

            # ---------------------------
            # ANALYTICS
            # ---------------------------
            {
                "title": _("Analytics"),
                "collapsible": False,
                "items": [
                    {
                        "title": _("Achievements"),
                        "icon": "emoji_events",
                        "link": reverse_lazy("journya_admin:analytics_achievement_changelist"),
                    },
                    {
                        "title": _("User Achievements"),
                        "icon": "verified_user",
                        "link": reverse_lazy("journya_admin:analytics_userachievement_changelist"),
                    },
                ],
            },
        ],
    },
}
