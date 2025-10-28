from django.utils.html import format_html
from django.contrib import admin
from .models import *

@admin.register(Staff)
class Staff(admin.ModelAdmin):
    readonly_fields = ('user_id',)
    list_display = ('id', 'name', 'user_id', 'share_btn')

    def get_list_display_links(self, request, list_display):
        return list_display
    
    def share_btn(self, obj):
        return format_html(
            """
            <span id="user_id_{0}" style="display: none">
                Name: {1}<br>
                User ID: {2}<br>
                Password: {3}
            </span>
            <button class="copy-btn btn btn-success" data-copy-target="user_id_{0}">Copy to share</button>
            """,
            obj.id, obj.name, obj.user_id, obj.password
        )
    share_btn.short_description = "Share"  

    class Media:
        js = ('admin/js/copy_to_clipboard.js',) 
              

@admin.register(StaffAttendance)
class StaffAttendance(admin.ModelAdmin):
    list_display = ('id', 'staff__name', 'date_time', 'action')
    list_filter = ('action',)

    def get_list_display_links(self, request, list_display):
        return list_display
    