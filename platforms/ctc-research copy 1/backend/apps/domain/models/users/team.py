"""Reconstructed from migrations — original source missing from checkout."""

import apps.domain.models.coupon
import colorfield.fields
import django.core.validators
import django.db.models.deletion
import django.utils.timezone
import modelcluster.fields
import modelsearch.index
import taggit.managers
import uuid
import wagtail.fields
import wagtail.models.preview
from django.conf import settings
from django.db import models
from modelcluster.models import ClusterableModel
from django.db.migrations.exceptions import IrreversibleError

class Team(ClusterableModel):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    name = models.CharField(help_text='Official name of the team', max_length=100, verbose_name='Team Name')
    slug = models.SlugField(help_text='URL-friendly version of the team name', max_length=100, unique=True, verbose_name='Slug')
    short_name = models.CharField(blank=True, help_text='Abbreviated name for display in tight spaces', max_length=50, verbose_name='Short Name')
    team_type = models.CharField(choices=[('departmental', 'Departmental Team'), ('project', 'Project Team'), ('cross_functional', 'Cross-functional Team'), ('task_force', 'Task Force'), ('committee', 'Committee'), ('community', 'Community of Practice'), ('innovation', 'Innovation Team'), ('operational', 'Operational Team')], default='departmental', help_text='Type of team and its primary purpose', max_length=20, verbose_name='Team Type')
    status = models.CharField(choices=[('active', 'Active'), ('planning', 'In Planning'), ('on_hold', 'On Hold'), ('completed', 'Completed'), ('archived', 'Archived')], default='active', help_text='Current operational status of the team', max_length=20, verbose_name='Team Status')
    purpose = models.TextField(blank=True, help_text='Primary purpose and mission of the team', verbose_name='Team Purpose')
    objectives = models.TextField(blank=True, help_text='Main objectives and goals for the team', verbose_name='Key Objectives')
    success_metrics = models.JSONField(blank=True, default=list, help_text='Key metrics to measure team success', verbose_name='Success Metrics')
    meeting_schedule = models.TextField(blank=True, help_text='Regular meeting days, times, and frequency', verbose_name='Meeting Schedule')
    color = models.CharField(blank=True, default='#3B82F6', help_text='Team color in hex format for visual identification', max_length=7, verbose_name='Team Color')
    icon = models.CharField(blank=True, help_text='Icon class name for team visual representation', max_length=50, verbose_name='Team Icon')
    max_members = models.PositiveIntegerField(blank=True, help_text='Maximum number of team members allowed', null=True, verbose_name='Maximum Members')
    requires_approval = models.BooleanField(default=False, help_text='New members require approval to join', verbose_name='Requires Approval')
    is_visible = models.BooleanField(default=True, help_text='Team is visible to other organization members', verbose_name='Visible to Organization')
    display_order = models.PositiveIntegerField(default=0, help_text='Order in which teams are displayed', verbose_name='Display Order')
    member_count = models.PositiveIntegerField(default=0, editable=False, help_text='Current number of active team members', verbose_name='Member Count')
    active_since = models.DateField(default=django.utils.timezone.now, help_text='Date when team became active', verbose_name='Active Since')
    last_activity = models.DateTimeField(blank=True, help_text='When the team was last active', null=True, verbose_name='Last Activity')
    department = models.ForeignKey(help_text='Department that this team belongs to', on_delete=django.db.models.deletion.CASCADE, related_name='teams', to='shared.department', verbose_name='Parent Department')
    deputy_leader = models.ForeignKey(blank=True, help_text='Secondary person responsible for this team', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='deputy_led_teams', to=settings.AUTH_USER_MODEL, verbose_name='Deputy Leader')
    image = models.ForeignKey(blank=True, help_text='Team photo or representative image', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='wagtailimages.image', verbose_name='Team Image')
    leader = models.ForeignKey(blank=True, help_text='Main person responsible for this team', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='led_teams', to=settings.AUTH_USER_MODEL, verbose_name='Team Leader')

    def __str__(self):
        department = getattr(self.department, 'name', '')
        return f"{department} — {self.name}" if department else self.name

    class Meta:
        verbose_name = 'Team'
        verbose_name_plural = 'Teams'
        db_table = 'teams'
        ordering = ['department', 'display_order', 'name']


class TeamMembership(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    role = models.CharField(choices=[('member', 'Team Member'), ('leader', 'Team Leader'), ('deputy_leader', 'Deputy Leader'), ('mentor', 'Mentor'), ('contributor', 'Contributor'), ('advisor', 'Advisor'), ('guest', 'Guest Member')], default='member', help_text='Primary role within the team', max_length=20, verbose_name='Team Role')
    status = models.CharField(choices=[('active', 'Active'), ('pending', 'Pending Approval'), ('inactive', 'Inactive'), ('on_leave', 'On Leave'), ('alumni', 'Alumni')], default='active', help_text='Current status of team membership', max_length=20, verbose_name='Membership Status')
    date_joined = models.DateField(default=django.utils.timezone.now, help_text='Date when member joined the team', verbose_name='Join Date')
    date_left = models.DateField(blank=True, help_text='Date when member left the team (if applicable)', null=True, verbose_name='Leave Date')
    is_primary_team = models.BooleanField(default=False, help_text="This is the member's primary team assignment", verbose_name='Primary Team')
    allocation_percentage = models.PositiveIntegerField(default=100, help_text='Percentage of time allocated to this team (0-100)', verbose_name='Time Allocation %')
    responsibilities = models.TextField(blank=True, help_text='Primary responsibilities within the team', verbose_name='Key Responsibilities')
    skills = models.JSONField(blank=True, default=list, help_text='Skills specifically relevant to this team role', verbose_name='Team-specific Skills')
    notes = models.TextField(blank=True, help_text='Additional notes about this team membership', verbose_name='Membership Notes')
    person = models.ForeignKey(limit_choices_to={'is_active': True, 'type': 'EMP'}, on_delete=django.db.models.deletion.CASCADE, related_name='team_memberships', to=settings.AUTH_USER_MODEL, verbose_name='Team Member')
    team = modelcluster.fields.ParentalKey(on_delete=django.db.models.deletion.CASCADE, related_name='memberships', to='shared.team', verbose_name='Team')

    class Meta:
        verbose_name = 'Team Membership'
        verbose_name_plural = 'Team Memberships'
        db_table = 'team_memberships'
        ordering = ['team', '-is_primary_team', 'role', 'person']


class TeamInvitation(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    email = models.EmailField(max_length=254, verbose_name='Invitee Email')
    role = models.CharField(choices=[('member', 'Team Member'), ('leader', 'Team Leader'), ('deputy_leader', 'Deputy Leader'), ('mentor', 'Mentor'), ('contributor', 'Contributor'), ('advisor', 'Advisor'), ('guest', 'Guest Member')], default='member', max_length=20)
    token = models.CharField(max_length=100, unique=True)
    expires_at = models.DateTimeField()
    is_accepted = models.BooleanField(default=False)
    accepted_at = models.DateTimeField(blank=True, null=True)
    invited_by = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sent_team_invitations', to=settings.AUTH_USER_MODEL)
    team = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='invitations', to='shared.team')

    class Meta:
        verbose_name = 'Team Invitation'
        verbose_name_plural = 'Team Invitations'
        ordering = ['-created_at']
