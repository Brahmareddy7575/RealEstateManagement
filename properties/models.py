from django.db import models

class Property(models.Model):
    llc_name = models.CharField(max_length=255, verbose_name="LLC Name")
    property_address = models.TextField(verbose_name="Property Address")
    buy_date = models.DateField(null=True, blank=True, verbose_name="Buy Date")
    buy_title = models.CharField(max_length=255, null=True, blank=True, verbose_name="Buy Title")
    seller = models.CharField(max_length=255, null=True, blank=True, verbose_name="Seller")
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Price")
    lender = models.CharField(max_length=255, null=True, blank=True, verbose_name="Lender")
    rehab_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Rehab Cost")
    sell_title = models.CharField(max_length=255, null=True, blank=True, verbose_name="Sell Title")
    sale_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Sale Price")
    sell_date = models.DateField(null=True, blank=True, verbose_name="Sell Date")
    arv = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="ARV")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cbs_properties'
        verbose_name = 'Property'
        verbose_name_plural = 'Properties'

    def __str__(self):
        return f"{self.llc_name} - {self.property_address[:30]}"

