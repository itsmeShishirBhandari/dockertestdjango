from rest_framework import serializers
from .models import *

# ==============================================================================
#  HELPER FUNCTION FOR ABSOLUTE URLs
# ==============================================================================

def get_full_url(request, image_field):
    """Helper to build a full absolute URL for an ImageField."""
    if image_field and hasattr(image_field, 'url'):
        return request.build_absolute_uri(image_field.url)
    return None

# ==============================================================================
#  CORE SHARED SERIALIZERS
# ==============================================================================

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']

# ==============================================================================
#  PROJECT SERIALIZERS
# ==============================================================================

class ProjectImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProjectImage
        fields = ['id', 'image_url', 'caption']

    def get_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.image)

class ProjectTestimonialSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectTestimonial
        fields = ['id', 'text', 'author', 'rating']

class ProjectListSerializer(serializers.ModelSerializer):
    """Serializer for project listings (e.g., on the main projects page)."""
    category = CategorySerializer(read_only=True)
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Project
        # The Project model has no slug, so we rely on ID for detail views.
        fields = ['id', 'title', 'category', 'location', 'cover_image_url', 'description']

    def get_cover_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.cover_image)

class ProjectDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    gallery = ProjectImageSerializer(many=True, read_only=True)
    testimonial = ProjectTestimonialSerializer(read_only=True)
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            'id', 'title', 'category', 'location', 'date', 'cover_image_url',
            'description', 'client', 'area', 'duration', 'budget', 'rating',
            'challenge', 'solution', 'features', 'gallery', 'testimonial'
        ]
        # Avoid '__all__' to explicitly add the cover_image_url
    
    def get_cover_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.cover_image)

# ==============================================================================
#  BLOG POST SERIALIZERS
# ==============================================================================

class BlogPostListSerializer(serializers.ModelSerializer):
    """Serializer for blog post listings."""
    category = CategorySerializer(read_only=True)
    cover_image_url = serializers.SerializerMethodField()
    author_details = serializers.SerializerMethodField() # Example of enhancing data

    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'slug', 'category', 'excerpt', 'author', 'author_details',
            'date', 'cover_image_url'
        ]

    def get_cover_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.cover_image)

    def get_author_details(self, obj):
        # In a real app, you might link this to a User or TeamMember model
        return {'name': obj.author}

class BlogPostDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = BlogPost
        exclude = ['cover_image'] # Exclude original field
    
    def get_cover_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.cover_image)

# ==============================================================================
#  SERVICE SERIALIZERS
# ==============================================================================

class ServiceBenefitSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceBenefit
        fields = ['id', 'benefit']

class ServiceProcessStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceProcessStep
        fields = ['id', 'step_number', 'title', 'description']
        
class ServiceFAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceFAQ
        fields = ['id', 'question', 'answer']

class ServiceListSerializer(serializers.ModelSerializer):
    """Serializer for the main services listing page."""
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = ['id', 'title', 'slug', 'icon_name', 'description', 'cover_image_url']

    def get_cover_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.cover_image)

class ServiceDetailSerializer(serializers.ModelSerializer):
    benefits = ServiceBenefitSerializer(many=True, read_only=True)
    process_steps = ServiceProcessStepSerializer(many=True, read_only=True)
    faqs = ServiceFAQSerializer(many=True, read_only=True)
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = [
            'id', 'title', 'slug', 'icon_name', 'description', 'long_description', 
            'cover_image_url', 'benefits', 'process_steps', 'faqs'
        ]

    def get_cover_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.cover_image)

# ==============================================================================
#  PAGE-SPECIFIC & OTHER SERIALIZERS
# ==============================================================================

class EnquirySerializer(serializers.ModelSerializer):
    class Meta:
        model = Enquiry
        fields = ['id', 'first_name', 'last_name', 'email', 'phone', 'project_type', 'budget', 'message']

class TeamMemberSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = TeamMember
        fields = ['id', 'name', 'role', 'image_url', 'description']

    def get_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.image)

class GlobalSettingsSerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()
    logo_light_url = serializers.SerializerMethodField()
    favicon_url = serializers.SerializerMethodField()
    
    class Meta:
        model = GlobalSettings
        # List all fields explicitly to include new URL fields
        fields = [
            'site_name', 'logo_url', 'logo_light_url', 'favicon_url', 'footer_address', 
            'footer_phone', 'footer_email', 'footer_copyright', 'facebook_url', 
            'instagram_url', 'linkedin_url', 'google_maps_embed_url'
        ]

    def get_logo_url(self, obj):
        return get_full_url(self.context.get('request'), obj.logo)

    def get_logo_light_url(self, obj):
        return get_full_url(self.context.get('request'), obj.logo_light)

    def get_favicon_url(self, obj):
        return get_full_url(self.context.get('request'), obj.favicon)

class AboutPageContentSerializer(serializers.ModelSerializer):
    hero_image_url = serializers.SerializerMethodField()

    class Meta:
        model = AboutPageContent
        fields = [
            'hero_title', 'hero_description', 'hero_image_url', 'story_title', 
            'story_content', 'values_title', 'team_title'
        ]

    def get_hero_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.hero_image)

# --- NESTED SERIALIZERS FOR HOMEPAGE ---

class HomePageTestimonialSerializer(serializers.ModelSerializer):
    """
    A specific testimonial serializer for the homepage that adds context
    from the related project, as seen in the JSX component design.
    """
    role = serializers.SerializerMethodField()
    # The JSX uses a placeholder for the image, as our model doesn't store one.
    
    class Meta:
        model = ProjectTestimonial
        fields = ['text', 'author', 'role', 'rating']

    def get_role(self, obj):
        # Combine project category and location to create a "role" as in the frontend
        if hasattr(obj, 'project') and obj.project:
            return f"{obj.project.category.name} Project, {obj.project.location}"
        return "Valued Client"

# ==============================================================================
#  MAIN HOME PAGE AGGREGATE SERIALIZER
# ==============================================================================

class HomePageContentSerializer(serializers.ModelSerializer):
    """
    This serializer aggregates all data needed for the homepage. It combines
    static content from the HomePageContent model with dynamic, nested data from
    other models like Projects, Services, Blog Posts, and Testimonials.
    
    NOTE: The view that uses this serializer will be responsible for annotating
    the HomePageContent object with the related querysets (e.g., featured_projects).
    """
    # === Image fields with full URLs ===
    dwh_image_url = serializers.SerializerMethodField()
    trusted_image_1_url = serializers.SerializerMethodField()
    trusted_image_2_url = serializers.SerializerMethodField()
    trusted_image_3_url = serializers.SerializerMethodField()
    trusted_image_4_url = serializers.SerializerMethodField()

    # === Nested dynamic data from other models ===
    # These will be populated in the view
    featured_services = ServiceListSerializer(many=True, read_only=True)
    featured_projects = ProjectListSerializer(many=True, read_only=True)
    featured_testimonials = HomePageTestimonialSerializer(many=True, read_only=True)
    recent_blog_posts = BlogPostListSerializer(many=True, read_only=True)

    class Meta:
        model = HomePageContent
        fields = [
            # Hero Section
            'hero_main_heading', 'hero_subheading', 'hero_welcome_text', 'hero_specialization_text',
            # Designing with Heart Section
            'dwh_title', 'dwh_description', 'dwh_image_url', 'dwh_years_experience',
            # Trusted Partner Section
            'trusted_title', 'trusted_description', 'trusted_image_1_url', 'trusted_image_2_url',
            'trusted_image_3_url', 'trusted_image_4_url',
            # Services Section
            'services_title', 'services_description', 'featured_services',
            # Portfolio Section
            'portfolio_title', 'portfolio_description', 'featured_projects',
            # Process Section
            'process_title', 'process_description',
            # Testimonials Section
            'testimonial_title', 'testimonial_description', 'featured_testimonials',
            # Blog Section
            'blog_title', 'blog_description', 'recent_blog_posts',
            # Final CTA Section
            'cta_title', 'cta_description',
        ]
        
    def get_dwh_image_url(self, obj):
        return get_full_url(self.context.get('request'), obj.dwh_image)
    
    def get_trusted_image_1_url(self, obj):
        return get_full_url(self.context.get('request'), obj.trusted_image_1)
        
    def get_trusted_image_2_url(self, obj):
        return get_full_url(self.context.get('request'), obj.trusted_image_2)
        
    def get_trusted_image_3_url(self, obj):
        return get_full_url(self.context.get('request'), obj.trusted_image_3)
        
    def get_trusted_image_4_url(self, obj):
        return get_full_url(self.context.get('request'), obj.trusted_image_4)
    
class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer']