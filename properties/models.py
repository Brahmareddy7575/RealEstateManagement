from django.db import models
from django.conf import settings

class Property(models.Model):
    # Primary Key as specified by SQL and User Requirements
    PropertyID = models.AutoField(primary_key=True, db_column='PropertyID', verbose_name="Property ID")
    
    # Columns from SQL REAL_ESTATE_PORTFOLIO definition
    llc_name = models.CharField(max_length=100, null=True, blank=True, db_column='LLCName', verbose_name="LLC Name")
    property_address = models.CharField(max_length=255, null=True, blank=True, db_column='PropertyAddress', verbose_name="Property Address")
    buy_date = models.DateTimeField(null=True, blank=True, db_column='BuyDate', verbose_name="Buy Date")
    buy_title = models.CharField(max_length=50, null=True, blank=True, db_column='BuyTitle', verbose_name="Buy Title")
    sell_title = models.CharField(max_length=50, null=True, blank=True, db_column='SellTitle', verbose_name="Sell Title")
    seller = models.CharField(max_length=50, null=True, blank=True, db_column='Seller', verbose_name="Seller")
    lender = models.CharField(max_length=50, null=True, blank=True, db_column='Lender', verbose_name="Lender")
    status = models.CharField(max_length=50, null=True, blank=True, db_column='Status', verbose_name="Status")
    price = models.DecimalField(max_digits=13, decimal_places=2, null=True, blank=True, db_column='BuyPrice', verbose_name="Buy Price / Price")
    x_price = models.DecimalField(max_digits=13, decimal_places=2, null=True, blank=True, db_column='XPrice', verbose_name="X Price")
    arv = models.CharField(max_length=50, null=True, blank=True, db_column='ARV', verbose_name="ARV")
    lending = models.DecimalField(max_digits=13, decimal_places=2, null=True, blank=True, db_column='Lending', verbose_name="Lending")
    buyer_part = models.DecimalField(max_digits=13, decimal_places=2, null=True, blank=True, db_column='BuyerPart', verbose_name="Buyer Part")
    lender_part = models.DecimalField(max_digits=13, decimal_places=2, null=True, blank=True, db_column='LenderPart', verbose_name="Lender Part")

    # Additional columns for other Excel sheets
    rehab_type = models.CharField(max_length=100, null=True, blank=True, db_column='RehabType', verbose_name="Rehab Type")
    ready_for_rehab_status = models.CharField(max_length=100, null=True, blank=True, db_column='ReadyForRehabStatus', verbose_name="Ready for Rehab Status")
    crew_name = models.CharField(max_length=100, null=True, blank=True, db_column='CrewName', verbose_name="Crew Name")
    rehab_status = models.CharField(max_length=100, null=True, blank=True, db_column='RehabStatus', verbose_name="Rehab Status")
    rehab_cost = models.DecimalField(max_digits=13, decimal_places=2, null=True, blank=True, db_column='RehabBudget', verbose_name="Rehab Cost / Budget")
    sell_date = models.DateTimeField(null=True, blank=True, db_column='SaleDate', verbose_name="Sell Date / Sale Date")
    sale_price = models.DecimalField(max_digits=13, decimal_places=2, null=True, blank=True, db_column='SalePrice', verbose_name="Sale Price")
    list_price = models.DecimalField(max_digits=13, decimal_places=2, null=True, blank=True, db_column='ListPrice', verbose_name="List Price")

    # Tracking & metadata fields
    stage_status = models.CharField(max_length=50, null=True, blank=True, db_index=True, verbose_name="Stage Status")
    in_portfolio = models.BooleanField(default=False, verbose_name="In Portfolio")
    notes = models.TextField(null=True, blank=True, verbose_name="Notes")
    is_deleted = models.BooleanField(default=False, verbose_name="Is Deleted")
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_properties', verbose_name="Modified By")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'REAL_ESTATE_PORTFOLIO'
        verbose_name = 'Property'
        verbose_name_plural = 'Properties'
        indexes = [
            models.Index(fields=['stage_status']),
            models.Index(fields=['is_deleted']),
        ]

    # Backward compatibility properties
    @property
    def sno(self):
        return self.PropertyID

    @sno.setter
    def sno(self, value):
        self.PropertyID = value

    @property
    def id(self):
        return self.PropertyID

    @id.setter
    def id(self, value):
        self.PropertyID = value

    @property
    def buy_price(self):
        return self.price

    @buy_price.setter
    def buy_price(self, value):
        self.price = value

    @property
    def rehab_budget(self):
        return self.rehab_cost

    @rehab_budget.setter
    def rehab_budget(self, value):
        self.rehab_cost = value

    @property
    def sale_date(self):
        return self.sell_date

    @sale_date.setter
    def sale_date(self, value):
        self.sell_date = value

    def __str__(self):
        addr = self.property_address[:30] if self.property_address else 'No Address'
        return f"{self.PropertyID}: {self.llc_name or 'No LLC'} - {addr}"


class PropertyDocument(models.Model):
    id = models.BigAutoField(primary_key=True)
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='documents', db_column='PropertyID', verbose_name="Property")
    document_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="Document Name")
    file = models.FileField(upload_to='property_documents/', verbose_name="Document File")
    document_type = models.CharField(max_length=100, null=True, blank=True, verbose_name="Document Type")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='uploaded_documents', verbose_name="Uploaded By")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="Uploaded At")
    notes = models.TextField(null=True, blank=True, verbose_name="Notes")

    class Meta:
        db_table = 'cbs_property_documents'
        verbose_name = 'Property Document'
        verbose_name_plural = 'Property Documents'
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.document_name or (self.file.name if self.file else f"Doc #{self.id}")


class PropertyUpdate(models.Model):
    id = models.BigAutoField(primary_key=True)
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='updates', db_column='PropertyID', verbose_name="Property")
    update_type = models.CharField(max_length=100, null=True, blank=True, verbose_name="Update Type")
    notes = models.TextField(null=True, blank=True, verbose_name="Notes")
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='property_updates', verbose_name="Updated By")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")

    class Meta:
        db_table = 'cbs_property_updates'
        verbose_name = 'Property Update'
        verbose_name_plural = 'Property Updates'
        ordering = ['-created_at']

    def __str__(self):
        return f"Update #{self.id} for Property #{self.property_id}"


class PropertyExpense(models.Model):
    id = models.BigAutoField(primary_key=True)
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='expenses', db_column='PropertyID', verbose_name="Property")
    expense_type = models.CharField(max_length=100, null=True, blank=True, verbose_name="Expense Type")
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Amount")
    expense_date = models.DateField(null=True, blank=True, verbose_name="Expense Date")
    payee = models.CharField(max_length=255, null=True, blank=True, verbose_name="Payee")
    notes = models.TextField(null=True, blank=True, verbose_name="Notes")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='property_expenses', verbose_name="Created By")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")

    class Meta:
        db_table = 'cbs_property_expenses'
        verbose_name = 'Property Expense'
        verbose_name_plural = 'Property Expenses'
        ordering = ['-expense_date', '-created_at']

    def __str__(self):
        return f"Expense #{self.id} - ${self.amount or 0} ({self.expense_type or 'General'})"


class PropertyAssignment(models.Model):
    id = models.BigAutoField(primary_key=True)
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='assignments', db_column='PropertyID', verbose_name="Property")
    assigned_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='property_assignments', verbose_name="Assigned User")
    crew_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="Crew / Contractor Name")
    role = models.CharField(max_length=100, null=True, blank=True, verbose_name="Assignment Role")
    assigned_date = models.DateField(null=True, blank=True, verbose_name="Assigned Date")
    notes = models.TextField(null=True, blank=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")

    class Meta:
        db_table = 'cbs_property_assignments'
        verbose_name = 'Property Assignment'
        verbose_name_plural = 'Property Assignments'
        ordering = ['-assigned_date', '-created_at']

    def __str__(self):
        return f"Assignment #{self.id} for Property #{self.property_id}: {self.crew_name or self.role}"
