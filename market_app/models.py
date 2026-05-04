from django.db import models
from django.contrib.auth.models import User


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('books', 'Books'),
        ('electronics', 'Electronics'),
        ('clothing', 'Clothing'),
        ('furniture', 'Furniture'),
        ('sports', 'Sports'),
        ('stationery', 'Stationery'),
        ('other', 'Other'),
    ]

    DEPARTMENT_CHOICES = [
        ('cse', 'Computer Science & Engineering'),
        ('ece', 'Electronics & Communication'),
        ('me', 'Mechanical Engineering'),
        ('ce', 'Civil Engineering'),
        ('eee', 'Electrical & Electronics'),
        ('it', 'Information Technology'),
        ('aids', 'AI & Data Science'),
        ('mba', 'MBA'),
        ('mca', 'MCA'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='other')
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    created_at = models.DateTimeField(auto_now_add=True)

    # Seller contact info
    contact = models.CharField(max_length=15, default='', help_text='Phone number buyers can reach you on')
    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES, default='other')

    # Sold status
    is_sold = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']
