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
from django.db.migrations.exceptions import IrreversibleError

class Organization(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    name = models.CharField(help_text='Official display name of the company', max_length=200, verbose_name='Company Name')
    legal_name = models.CharField(blank=True, help_text='Official legal name if different from display name', max_length=200, verbose_name='Legal Name')
    slug = models.SlugField(help_text='URL-friendly version of the company name', max_length=200, unique=True, verbose_name='Slug')
    company_type = models.CharField(choices=[('client', 'Client'), ('supplier', 'Supplier'), ('partner', 'Partner'), ('vendor', 'Vendor'), ('competitor', 'Competitor'), ('educational', 'Educational Institution'), ('academic', 'Academic Institution'), ('internal', 'Internal Organization'), ('other', 'Other')], default='client', help_text='Primary classification of the company relationship', max_length=20, verbose_name='Company Type')
    website = models.URLField(blank=True, help_text='Primary company website URL', verbose_name='Website')
    email = models.EmailField(blank=True, help_text='General contact email address', max_length=254, verbose_name='General Email')
    phone = models.CharField(blank=True, help_text='Main company phone number', max_length=20, verbose_name='Phone Number')
    address = models.TextField(blank=True, help_text='Primary business address', verbose_name='Address')
    country = models.CharField(blank=True, help_text='Company headquarters country', max_length=100, verbose_name='Country')
    timezone = models.CharField(blank=True, default='UTC', help_text='Primary business timezone', max_length=50, verbose_name='Timezone')
    industry = models.CharField(choices=[('technology', 'Technology'), ('healthcare', 'Healthcare'), ('education', 'Education'), ('finance', 'Finance & Banking'), ('retail', 'Retail & E-commerce'), ('manufacturing', 'Manufacturing'), ('consulting', 'Consulting'), ('non_profit', 'Non-Profit'), ('government', 'Government'), ('other', 'Other')], default='other', help_text='Primary industry sector', max_length=20, verbose_name='Industry')
    company_size = models.CharField(blank=True, choices=[('micro', 'Micro (1-10)'), ('small', 'Small (11-50)'), ('medium', 'Medium (51-200)'), ('large', 'Large (201-1000)'), ('enterprise', 'Enterprise (1000+)')], help_text='Approximate number of employees', max_length=20, verbose_name='Company Size')
    employee_count = models.PositiveIntegerField(blank=True, help_text='Exact number of employees (if known)', null=True, verbose_name='Employee Count')
    founded_year = models.PositiveIntegerField(blank=True, help_text='Year the company was founded', null=True, verbose_name='Founded Year')
    tax_id = models.CharField(blank=True, help_text='Business tax identification number', max_length=100, verbose_name='Tax ID/VAT Number')
    registration_number = models.CharField(blank=True, help_text='Company registration or business number', max_length=100, verbose_name='Registration Number')
    brand_color = models.CharField(blank=True, help_text='Primary brand color in hex format', max_length=7, verbose_name='Brand Color')
    is_displayed = models.BooleanField(default=False, help_text='Display this company in public directories and partner pages', verbose_name='Display Publicly')
    partnership_level = models.CharField(blank=True, choices=[('strategic', 'Strategic Partner'), ('premium', 'Premium Partner'), ('standard', 'Standard Partner'), ('affiliate', 'Affiliate Partner')], help_text='Level of partnership (for partner companies only)', max_length=20, verbose_name='Partnership Level')
    partnership_start_date = models.DateField(blank=True, help_text='When the partnership began', null=True, verbose_name='Partnership Start Date')
    is_educational = models.BooleanField(default=False, help_text='This company is an educational institution', verbose_name='Educational Institution')
    accreditation = models.TextField(blank=True, help_text='Educational accreditations and certifications', verbose_name='Accreditations')
    institution_type = models.CharField(blank=True, choices=[('university', 'University'), ('college', 'College'), ('school', 'School'), ('training', 'Training Center'), ('online', 'Online Institution')], help_text='Type of educational institution', max_length=50, verbose_name='Institution Type')
    annual_revenue = models.DecimalField(blank=True, decimal_places=2, help_text='Annual revenue in local currency', max_digits=15, null=True, verbose_name='Annual Revenue')
    currency = models.CharField(default='USD', help_text='Primary currency for financial data', max_length=3, verbose_name='Currency')
    is_active = models.BooleanField(default=True, help_text='Company is currently active and engaged', verbose_name='Active')
    is_verified = models.BooleanField(default=False, help_text='Company information has been verified', verbose_name='Verified')
    notes = models.TextField(blank=True, help_text='Additional internal notes about the company', verbose_name='Internal Notes')
    logo = models.ForeignKey(blank=True, help_text='Official company logo', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='wagtailimages.image', verbose_name='Company Logo')
    parent_company = models.ForeignKey(blank=True, help_text='Parent or holding company', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='subsidiaries', to='shared.organization', verbose_name='Parent Company')
    relationship_manager = models.ForeignKey(blank=True, help_text='Primary contact person within our organization', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='managed_companies', to=settings.AUTH_USER_MODEL, verbose_name='Relationship Manager')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Company'
        verbose_name_plural = 'Companies'
        db_table = 'companies'
        ordering = ['name']


class Department(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    name = models.CharField(help_text='Official name of the department', max_length=100, verbose_name='Department Name')
    code = models.CharField(blank=True, help_text='Internal department code or abbreviation', max_length=20, verbose_name='Department Code')
    slug = models.SlugField(blank=True, help_text='URL-friendly version of the department name', max_length=100, verbose_name='Slug')
    function = models.CharField(choices=[('executive', 'Executive'), ('sales', 'Sales'), ('marketing', 'Marketing'), ('finance', 'Finance'), ('hr', 'Human Resources'), ('it', 'Information Technology'), ('operations', 'Operations'), ('product', 'Product Development'), ('customer_service', 'Customer Service'), ('r_d', 'Research & Development'), ('legal', 'Legal'), ('other', 'Other')], default='other', help_text='Primary business function of the department', max_length=20, verbose_name='Department Function')
    budget = models.DecimalField(blank=True, decimal_places=2, help_text='Annual operating budget for the department', max_digits=12, null=True, verbose_name='Annual Budget')
    budget_year = models.PositiveIntegerField(default=2026, help_text='Year for which the budget is allocated', verbose_name='Budget Year')
    mission = models.TextField(blank=True, help_text='Mission statement and primary purpose', verbose_name='Department Mission')
    objectives = models.TextField(blank=True, help_text='Main objectives and goals for the department', verbose_name='Key Objectives')
    location = models.CharField(blank=True, help_text='Primary physical location of the department', max_length=200, verbose_name='Location')
    color = models.CharField(blank=True, default='#6B7280', help_text='Color for visual identification of the department', max_length=7, verbose_name='Department Color')
    employee_count = models.PositiveIntegerField(default=0, help_text='Number of employees in this department', verbose_name='Employee Count')
    team_count = models.PositiveIntegerField(default=0, help_text='Number of teams in this department', verbose_name='Team Count')
    service_count = models.PositiveIntegerField(default=0, help_text='Number of services managed by this department', verbose_name='Service Count')
    deputy_manager = models.ForeignKey(blank=True, help_text='Secondary manager supporting the department head', limit_choices_to={'is_active': True, 'type': 'EMP'}, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='deputy_managed_departments', to=settings.AUTH_USER_MODEL, verbose_name='Deputy Manager')
    manager = models.ForeignKey(blank=True, help_text='Primary manager responsible for the department', limit_choices_to={'is_active': True, 'type': 'EMP'}, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='managed_departments', to=settings.AUTH_USER_MODEL, verbose_name='Department Manager')
    parent_department = models.ForeignKey(blank=True, help_text='Parent department for hierarchical organization', null=True, on_delete=django.db.models.deletion.CASCADE, related_name='sub_departments', to='shared.department', verbose_name='Parent Department')
    company = models.ForeignKey(help_text='Parent company organization', on_delete=django.db.models.deletion.CASCADE, related_name='departments', to='shared.organization', verbose_name='Company')
    services = models.ManyToManyField(blank=True, help_text='Services provided or managed by this department', related_name='departments', to='shared.service', verbose_name='Department Services')

    class Meta:
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'
        db_table = 'departments'
        ordering = ['company', 'function', 'name']
