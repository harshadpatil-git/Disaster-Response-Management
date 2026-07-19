from django.db import models

class SafetyCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, help_text="Bootstrap icon class name, e.g. bi-tsunami")
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['order']
        verbose_name_plural = "Safety Categories"

class SafetyTip(models.Model):
    category = models.ForeignKey(SafetyCategory, on_delete=models.CASCADE, related_name='tips')
    is_do = models.BooleanField(help_text="True = Do, False = Don't")
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        prefix = '✅ DO' if self.is_do else '❌ DON\'T'
        return f"{prefix}: {self.text[:40]}..."

    class Meta:
        ordering = ['order']
