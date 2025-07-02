# api/models.py

import uuid
from django.db import models
from django.utils.text import slugify
from solo.models import SingletonModel
from ckeditor.fields import RichTextField

# ==============================================================================
#  HELPER FUNCTION FOR UNIQUE SLUGS
# ==============================================================================

def create_unique_slug(instance, new_slug=None):
    slug = new_slug or slugify(instance.title)
    if not slug:
        slug = uuid.uuid4().hex[:8]
    Klass = instance.__class__
    qs = Klass.objects.filter(slug=slug)
    if instance.pk:
        qs = qs.exclude(pk=instance.pk)
    if qs.exists():
        rand_suffix = uuid.uuid4().hex[:4]
        slug = f"{slug}-{rand_suffix}"
        return create_unique_slug(instance, new_slug=slug)
    return slug

# ==============================================================================
#  CORE SHARED MODELS
# ==============================================================================

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']
    def __str__(self):
        return self.name
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

# ==============================================================================
#  PROJECT MODELS
# ==============================================================================

class Project(models.Model):
    title = models.CharField(max_length=200)
    category = models.ForeignKey(Category, related_name='projects', on_delete=models.SET_NULL, null=True, blank=True)
    location = models.CharField(max_length=100)
    date = models.DateField()
    cover_image = models.ImageField(upload_to='projects/covers/')
    description = models.TextField(help_text="Short summary for project listing cards.") # Kept as plain text for cards
    client = models.CharField(max_length=100, blank=True)
    area = models.CharField(max_length=50, help_text="e.g., 2,500 sq ft", blank=True)
    duration = models.CharField(max_length=50, help_text="e.g., 4 months", blank=True)
    budget = models.CharField(max_length=100, blank=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, blank=True, null=True)
    challenge = RichTextField(blank=True) # UPDATED: Changed to RichTextField
    solution = RichTextField(blank=True) # UPDATED: Changed to RichTextField
    features = RichTextField(blank=True, help_text="Use bullet points for key features.")
    class Meta:
        ordering = ['-date']
    def __str__(self):
        return self.title

class ProjectImage(models.Model):
    project = models.ForeignKey(Project, related_name='gallery', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='projects/gallery/')
    caption = models.CharField(max_length=200, blank=True)
    def __str__(self):
        return f"Image for {self.project.title}"

class ProjectTestimonial(models.Model):
    project = models.OneToOneField(Project, related_name='testimonial', on_delete=models.CASCADE)
    text = RichTextField() # UPDATED: Changed to RichTextField
    author = models.CharField(max_length=100)
    rating = models.IntegerField(default=5, help_text="Rating from 1 to 5.")
    def __str__(self):
        return f"Testimonial for {self.project.title}"

# ==============================================================================
#  BLOG MODELS
# ==============================================================================

class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    category = models.ForeignKey(Category, related_name='blog_posts', on_delete=models.SET_NULL, null=True, blank=True)
    excerpt = models.TextField(help_text="A short summary of the post.") # Kept as plain text for cards/meta
    author = models.CharField(max_length=100)
    date = models.DateField()
    cover_image = models.ImageField(upload_to='blogs/')
    content = RichTextField()
    tags = models.CharField(max_length=200, blank=True, help_text="Comma-separated tags.")
    class Meta:
        ordering = ['-date']
    def __str__(self):
        return self.title
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = create_unique_slug(self)
        super().save(*args, **kwargs)

# ==============================================================================
#  SERVICES MODELS
# ==============================================================================

class Service(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    icon_name = models.CharField(max_length=50, help_text="Name of the Lucide icon, e.g., 'Home', 'Building'.", blank=True)
    description = models.TextField(help_text="Short summary for the services list page.")
    long_description = RichTextField(help_text="Detailed description for the service's own page.")
    cover_image = models.ImageField(upload_to='services/')
    def __str__(self):
        return self.title
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = create_unique_slug(self)
        super().save(*args, **kwargs)

class ServiceBenefit(models.Model):
    service = models.ForeignKey(Service, related_name='benefits', on_delete=models.CASCADE)
    benefit = models.CharField(max_length=255)

class ServiceProcessStep(models.Model):
    service = models.ForeignKey(Service, related_name='process_steps', on_delete=models.CASCADE)
    step_number = models.CharField(max_length=2, help_text="e.g., 01, 02")
    title = models.CharField(max_length=200)
    description = RichTextField() # UPDATED: Changed to RichTextField

class ServiceFAQ(models.Model):
    service = models.ForeignKey(Service, related_name='faqs', on_delete=models.CASCADE)
    question = models.CharField(max_length=255)
    answer = RichTextField() # UPDATED: Changed to RichTextField

# ==============================================================================
#  CONTACT ENQUIRY & TEAM MEMBER MODELS
# ==============================================================================
class Enquiry(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    project_type = models.CharField(max_length=100, blank=True)
    budget = models.CharField(max_length=100, blank=True)
    message = models.TextField() # User input should always be plain text for security
    submitted_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        verbose_name_plural = "Enquiries"
        ordering = ['-submitted_at']
    def __str__(self):
        return f"Enquiry from {self.first_name} {self.last_name}"

class TeamMember(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    image = models.ImageField(upload_to='team/')
    description = RichTextField(blank=True) # UPDATED: Changed to RichTextField
    order = models.PositiveIntegerField(default=0, help_text="Order in which the member appears.")
    class Meta:
        ordering = ['order']
    def __str__(self):
        return self.name


class GlobalSettings(SingletonModel):
    # --- Brand Identity ---
    site_name = models.CharField(max_length=100, default="Interior Points PVT.LTD.")
    logo = models.ImageField(upload_to='logos/', blank=True, null=True, help_text="Primary site logo (for light backgrounds).")
    logo_light = models.ImageField(upload_to='logos/', blank=True, null=True, help_text="Logo for dark backgrounds (e.g., footer).")
    favicon = models.ImageField(upload_to='logos/', blank=True, null=True, help_text="Icon for the browser tab (.ico or .png).")
    # --- Footer Content ---
    footer_address = models.CharField(max_length=255, blank=True, help_text="e.g., Anamnagar, Kathmandu, Nepal")
    footer_phone = models.CharField(max_length=50, blank=True, help_text="e.g., +977-98XXXXXXXX")
    footer_email = models.EmailField(blank=True, help_text="e.g., info@interiorpoints.com")
    footer_copyright = models.CharField(max_length=255, blank=True, default="© 2025 Interior Points. All Rights Reserved.")
    # --- Social Media Links ---
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    # --- Other ---
    google_maps_embed_url = models.URLField(max_length=500, blank=True, help_text="The 'src' URL from Google Maps embed code.")
    class Meta:
        verbose_name = "Site-Wide Global Settings"
    def __str__(self):
        return "Site-Wide Global Settings"

class HomePageContent(SingletonModel):
    # === HERO SECTION ===
    hero_main_heading = models.CharField(max_length=200, blank=True, default="INTERIOR")
    hero_subheading = models.CharField(max_length=200, blank=True, default="POINTS PVT.LTD.")
    hero_welcome_text = models.CharField(max_length=200, blank=True, default="Welcome To Interior Points Nepal")
    hero_specialization_text = RichTextField(blank=True, default="We specialize in creating personalized, functional, and stylish interiors that reflect your unique vision.")

    # === DESIGNING WITH HEART SECTION ===
    dwh_title = models.CharField("DWH Title", max_length=200, blank=True, default="Designing with Heart, Crafting with Soul")
    dwh_description = RichTextField("DWH Description", blank=True, default="At Interior Points Nepal, we believe that every space tells a story...")
    dwh_image = models.ImageField("DWH Image", upload_to='homepage/', blank=True, null=True)
    dwh_years_experience = models.CharField("DWH Years Experience", max_length=10, blank=True, default="15+")

    # === TRUSTED PARTNER SECTION ===
    trusted_title = models.CharField("Trusted Partner Title", max_length=200, blank=True, default="Your Trusted Partner in Interior Design & Decoration")
    trusted_description = RichTextField("Trusted Partner Description", blank=True, default="With over 15 years of experience...")
    trusted_image_1 = models.ImageField("Trusted Partner Image 1", upload_to='homepage/', blank=True, null=True, help_text="Top-left image.")
    trusted_image_2 = models.ImageField("Trusted Partner Image 2", upload_to='homepage/', blank=True, null=True, help_text="Bottom-left image.")
    trusted_image_3 = models.ImageField("Trusted Partner Image 3", upload_to='homepage/', blank=True, null=True, help_text="Top-right image.")
    trusted_image_4 = models.ImageField("Trusted Partner Image 4", upload_to='homepage/', blank=True, null=True, help_text="Bottom-right image.")
    
    # === SERVICES SECTION ===
    services_title = models.CharField("Services Section Title", max_length=200, blank=True, default="Innovative Design & Renovation Services for Every Need")
    services_description = RichTextField("Services Section Description", blank=True, default="From residential homes to commercial spaces...")

    # === PORTFOLIO SECTION ===
    portfolio_title = models.CharField("Portfolio Section Title", max_length=200, blank=True, default="Creative projects that define our style")
    portfolio_description = RichTextField("Portfolio Section Description", blank=True, default="Explore our portfolio of completed projects...")

    # === PROCESS SECTION ===
    process_title = models.CharField("Process Section Title", max_length=200, blank=True, default="From concept to completion in our working process")
    process_description = RichTextField("Process Section Description", blank=True, default="Our systematic approach ensures every project is delivered on time...")
    
    # === TESTIMONIALS SECTION ===
    testimonial_title = models.CharField("Testimonial Section Title", max_length=200, blank=True, default="Trusted by thousands of people & companies")
    testimonial_description = RichTextField("Testimonial Section Description", blank=True, default="What our clients say about working with us")

    # === BLOG SECTION ===
    blog_title = models.CharField("Blog Section Title", max_length=200, blank=True, default="Our Latest Blog Posts")
    blog_description = RichTextField("Blog Section Description", blank=True, default="Stay updated with the latest interior design trends...")

    # === FINAL CTA SECTION ===
    cta_title = models.CharField("Final CTA Title", max_length=200, blank=True, default="Ready to Transform Your Space?")
    cta_description = RichTextField("Final CTA Description", blank=True, default="Let's discuss your interior design project...")

    class Meta:
        verbose_name = "Home Page Content"
    def __str__(self):
        return "Home Page Content"

class AboutPageContent(SingletonModel):
    hero_title = models.CharField(max_length=200, blank=True)
    hero_description = RichTextField(blank=True) # UPDATED
    hero_image = models.ImageField(upload_to='aboutpage/', blank=True, null=True)
    story_title = models.CharField(max_length=200, blank=True)
    story_content = RichTextField(blank=True)
    values_title = models.CharField(max_length=200, blank=True)
    team_title = models.CharField(max_length=200, blank=True)
    class Meta:
        verbose_name = "About Page Content"
    def __str__(self):
        return "About Page Content"
    
class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = RichTextField()
    order = models.PositiveIntegerField(default=0, help_text="Order in which the FAQ appears.")
    is_active = models.BooleanField(default=True, help_text="Only active FAQs will be displayed on the site.")

    class Meta:
        ordering = ['order']
        verbose_name = "Frequently Asked Question"
        verbose_name_plural = "Frequently Asked Questions"

    def __str__(self):
        return self.question