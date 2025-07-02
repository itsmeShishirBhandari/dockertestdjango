from rest_framework import viewsets, generics, status
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import *
from .serializers import *


class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Project.objects.select_related('category').all().order_by('-date')
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {'category__slug': ['exact']}

    def get_serializer_class(self):
        if self.action == 'list':
            return ProjectListSerializer
        return ProjectDetailSerializer

    def get_serializer_context(self):
        return {'request': self.request}

class BlogPostViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BlogPost.objects.select_related('category').all().order_by('-date')
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {'category__slug': ['exact']}

    def get_serializer_class(self):
        if self.action == 'list':
            return BlogPostListSerializer
        return BlogPostDetailSerializer

    def get_serializer_context(self):
        return {'request': self.request}

class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Service.objects.all()
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.action == 'list':
            return ServiceListSerializer
        return ServiceDetailSerializer

    def get_serializer_context(self):
        return {'request': self.request}

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = 'slug'

class TeamMemberViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TeamMember.objects.all().order_by('order')
    serializer_class = TeamMemberSerializer
    
    def get_serializer_context(self):
        return {'request': self.request}


class EnquiryCreateView(generics.CreateAPIView):
    queryset = Enquiry.objects.all()
    serializer_class = EnquirySerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(
            {"message": "Enquiry submitted successfully. We will get back to you shortly."},
            status=status.HTTP_201_CREATED,
            headers=headers
        )


class GlobalSettingsView(generics.RetrieveAPIView):
    serializer_class = GlobalSettingsSerializer
    
    def get_object(self):
        return GlobalSettings.get_solo()

    def get_serializer_context(self):
        return {'request': self.request}

class HomePageContentView(generics.RetrieveAPIView):
    serializer_class = HomePageContentSerializer

    def get_object(self):
        home_content = HomePageContent.get_solo()

        featured_services = Service.objects.all()[:3]
        featured_projects = Project.objects.select_related('category').order_by('-date')[:6]
        featured_testimonials = ProjectTestimonial.objects.select_related('project', 'project__category').order_by('-project__date')[:3]
        recent_blog_posts = BlogPost.objects.select_related('category').order_by('-date')[:3]

        home_content.featured_services = featured_services
        home_content.featured_projects = featured_projects
        home_content.featured_testimonials = featured_testimonials
        home_content.recent_blog_posts = recent_blog_posts
        
        return home_content
    
    def get_serializer_context(self):
        return {'request': self.request}

class AboutPageContentView(generics.RetrieveAPIView):
    serializer_class = AboutPageContentSerializer

    def get_object(self):
        about_content = AboutPageContent.get_solo()
        about_content.team_members = TeamMember.objects.all().order_by('order')
        
        return about_content

    def get_serializer_context(self):
        return {'request': self.request}
    
class FAQViewSet(viewsets.ReadOnlyModelViewSet):
    
    serializer_class = FAQSerializer
    queryset = FAQ.objects.filter(is_active=True)