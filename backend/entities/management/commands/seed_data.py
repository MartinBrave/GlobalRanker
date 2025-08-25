from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils.text import slugify
from faker import Faker
import random

from entities.models import Category, Entity, Comment


class Command(BaseCommand):
    help = "Seed initial categories, entities, and comments for demo"

    def handle(self, *args, **options):
        fake = Faker()

        # Ensure an admin user exists
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin12345')
            self.stdout.write(self.style.SUCCESS('Created admin: admin/admin12345'))

        categories = [
            ("Movies", "All movies across genres"),
            ("Doctors", "Medical professionals"),
            ("Restaurants", "Places to eat and dine"),
            ("Books", "Fiction and non-fiction"),
        ]
        category_objs = []
        for name, desc in categories:
            obj, _ = Category.objects.get_or_create(
                slug=slugify(name),
                defaults={"name": name, "description": desc},
            )
            category_objs.append(obj)

        users = list(User.objects.all())
        if not users:
            users.append(User.objects.create_user('demo', 'demo@example.com', 'demo12345'))

        # Create entities per category
        for category in category_objs:
            for _ in range(15):
                name = fake.unique.company() if category.name != 'Movies' else fake.unique.catch_phrase()
                slug = slugify(f"{name}-{fake.unique.random_int(1, 9999)}")
                entity, created = Entity.objects.get_or_create(
                    slug=slug,
                    defaults={
                        'name': name,
                        'category': category,
                        'description': fake.text(max_nb_chars=200),
                        'location': fake.city() if category.name in ['Doctors', 'Restaurants'] else '',
                        'elo_rating': random.uniform(900, 1200),
                        'created_by': random.choice(users),
                    }
                )
                if created:
                    # Add comments
                    for _ in range(random.randint(2, 6)):
                        Comment.objects.create(
                            entity=entity,
                            user=random.choice(users),
                            text=fake.sentence(nb_words=16),
                            rating=random.randint(1, 5),
                        )

        self.stdout.write(self.style.SUCCESS('Seeded demo data successfully.'))

