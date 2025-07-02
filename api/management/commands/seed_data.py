# api/management/commands/seed_data.py

import random
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from faker import Faker
from api.models import (
    Category, Project, ProjectImage, ProjectTestimonial,
    BlogPost, Service, ServiceBenefit, ServiceProcessStep, ServiceFAQ,
    TeamMember, GlobalSettings, HomePageContent, AboutPageContent
)

# Initialize Faker for generating random data
fake = Faker()

class Command(BaseCommand):
    help = 'Seeds the database with dummy data for the interior design website'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to seed the database...'))

        # Clean up old data to prevent duplicates
        self.clean_data()

        # Create data
        self.create_categories()
        self.create_services()
        self.create_projects()
        self.create_blog_posts()
        self.create_team_members()
        self.create_singleton_pages()

        self.stdout.write(self.style.SUCCESS('Database has been successfully seeded!'))

    def clean_data(self):
        self.stdout.write('Cleaning up old data...')
        Project.objects.all().delete()
        Category.objects.all().delete()
        BlogPost.objects.all().delete()
        Service.objects.all().delete()
        TeamMember.objects.all().delete()
        GlobalSettings.objects.all().delete()
        HomePageContent.objects.all().delete()
        AboutPageContent.objects.all().delete()

    def create_categories(self):
        self.stdout.write('Creating categories...')
        categories = [
            "Residential", "Commercial", "Hospitality", "Healthcare", 
            "Design Tips", "Trends", "Renovation"
        ]
        for cat_name in categories:
            Category.objects.create(name=cat_name, slug=slugify(cat_name))
        self.stdout.write(self.style.SUCCESS(f'{len(categories)} categories created.'))

    def create_services(self):
        self.stdout.write('Creating services...')
        services_data = [
            {
                "title": "Residential Interior Design",
                "icon_name": "Home",
                "description": "Transform your home into a beautiful, functional living space that reflects your personality and lifestyle.",
                "long_description": "<p>Our residential service covers everything from single room makeovers to complete home transformations. We focus on creating spaces that are not only aesthetically pleasing but also perfectly suited to your daily life.</p>",
                "benefits": ["Increased property value", "Personalized design solutions", "Improved functionality"],
                "process_steps": [
                    {"step_number": "01", "title": "Discovery Call", "description": "We get to know you and your vision for the space."},
                    {"step_number": "02", "title": "Concept Design", "description": "We present mood boards and initial 3D concepts."},
                ],
                "faqs": [
                    {"question": "How long does a room design take?", "answer": "Typically 2-4 weeks from concept to completion."}
                ]
            },
            {
                "title": "Commercial Space Design",
                "icon_name": "Building",
                "description": "Create professional, productive work environments that enhance your business image.",
                "long_description": "<p>We design offices, retail spaces, and restaurants that are both beautiful and functional, ensuring a great experience for your customers and employees.</p>",
                "benefits": ["Enhanced brand image", "Improved employee productivity", "Better customer experience"],
                "process_steps": [
                    {"step_number": "01", "title": "Brand Analysis", "description": "Understanding your brand and business goals."},
                    {"step_number": "02", "title": "Space Planning", "description": "Optimizing layout for workflow and customer flow."},
                ],
                "faqs": [
                    {"question": "Do you handle construction?", "answer": "We manage the entire project, including coordinating with contractors."}
                ]
            }
        ]
        
        for data in services_data:
            service = Service.objects.create(
                title=data['title'],
                slug=slugify(data['title']),
                icon_name=data['icon_name'],
                description=data['description'],
                long_description=data['long_description']
            )
            for benefit in data['benefits']:
                ServiceBenefit.objects.create(service=service, benefit=benefit)
            for step in data['process_steps']:
                ServiceProcessStep.objects.create(service=service, **step)
            for faq in data['faqs']:
                ServiceFAQ.objects.create(service=service, **faq)
        self.stdout.write(self.style.SUCCESS(f'{len(services_data)} services created.'))


    def create_projects(self):
        self.stdout.write('Creating projects...')
        categories = list(Category.objects.filter(name__in=["Residential", "Commercial", "Hospitality"]))
        for i in range(10):
            project = Project.objects.create(
                title=f"Elegant {random.choice(categories).name} Project {i+1}",
                category=random.choice(categories),
                location=fake.city(),
                date=fake.date_between(start_date='-2y', end_date='today'),
                description=fake.paragraph(nb_sentences=3),
                client=f"{fake.company()} Inc.",
                area=f"{random.randint(1000, 5000)} sq ft",
                duration=f"{random.randint(2, 8)} months",
                budget=f"NPR {random.randint(5, 50)},00,000",
                rating=round(random.uniform(4.5, 5.0), 1),
                challenge="The primary challenge was to maximize natural light while maintaining privacy.",
                solution="We introduced large, strategically placed windows and used a light color palette.",
                features="<ul><li>Open-plan living</li><li>Custom cabinetry</li><li>Smart home integration</li></ul>"
            )
            # Create a testimonial for some projects
            if i % 2 == 0:
                ProjectTestimonial.objects.create(
                    project=project,
                    text=fake.paragraph(nb_sentences=2),
                    author=fake.name(),
                    rating=5
                )
            # Add gallery images
            for _ in range(3):
                ProjectImage.objects.create(project=project)
        self.stdout.write(self.style.SUCCESS('10 projects created.'))


    def create_blog_posts(self):
        self.stdout.write('Creating blog posts...')
        categories = list(Category.objects.filter(name__in=["Design Tips", "Trends", "Renovation"]))
        for i in range(8):
            title = f"The Ultimate Guide to {random.choice(categories).name} in 2025"
            BlogPost.objects.create(
                title=title,
                slug=slugify(title),
                category=random.choice(categories),
                excerpt=fake.paragraph(nb_sentences=2),
                author=fake.name(),
                date=fake.date_between(start_date='-1y', end_date='today'),
                content=f"<h2>Introduction</h2><p>{fake.paragraph(nb_sentences=5)}</p><h2>Main Points</h2><p>{fake.paragraph(nb_sentences=8)}</p>",
                tags="design, modern, nepal"
            )
        self.stdout.write(self.style.SUCCESS('8 blog posts created.'))

    def create_team_members(self):
        self.stdout.write('Creating team members...')
        team_data = [
            {"name": "Rajesh Sharma", "role": "Founder & Lead Designer", "description": "With over 10 years of experience, Rajesh leads our design vision."},
            {"name": "Priya Thapa", "role": "Senior Interior Designer", "description": "Priya specializes in residential design and has a keen eye for color and texture."},
            {"name": "Amit Gurung", "role": "Project Manager", "description": "Amit ensures all projects run smoothly from conception to completion."}
        ]
        for i, member_data in enumerate(team_data):
            TeamMember.objects.create(order=i, **member_data)
        self.stdout.write(self.style.SUCCESS(f'{len(team_data)} team members created.'))

    def create_singleton_pages(self):
        self.stdout.write('Creating singleton page content...')
        GlobalSettings.objects.create(
            site_name="Interior Points PVT.LTD.",
            footer_address="Shankhamul, Kathmandu, Nepal",
            footer_phone="+977-98XXXXXXXX",
            footer_email="info@interiorpoints.com.np",
            facebook_url="https://facebook.com",
            instagram_url="https://instagram.com",
            linkedin_url="https://linkedin.com",
            google_maps_embed_url="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d220.82226946040424!2d85.33178283863428!3d27.68156333434719!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x39eb19839822cfc3%3A0x33084571b7dbae83!2sMr.%20Biryani!5e0!3m2!1sen!2snp!4v1751347824678!5m2!1sen!2snp"
        )
        HomePageContent.objects.create(
            hero_main_heading="INTERIOR POINTS",
            hero_subheading="PVT.LTD.",
            hero_welcome_text="Welcome to Interior Points Nepal",
            hero_specialization_text="We specialize in creating personalized, functional, and stylish interiors that reflect your unique vision.",
            dwh_title="Designing with Heart, Crafting with Soul",
            dwh_description="Our passionate team combines creativity with functionality to create interiors that not only look stunning but also enhance your daily living experience.",
            dwh_years_experience="15+"
        )
        AboutPageContent.objects.create(
            hero_title="About Interior Points",
            hero_description="We are a team dedicated to transforming spaces into beautiful, functional environments.",
            story_title="Our Journey",
            story_content="<p>Founded with a vision to redefine spaces, we have grown from a small studio to a leading design firm in Nepal, marked by countless successful projects.</p>",
            values_title="Our Core Values",
            team_title="Meet Our Creative Team"
        )
        self.stdout.write(self.style.SUCCESS('Singleton page content created.'))