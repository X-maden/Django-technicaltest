from django.core.management.base import BaseCommand
from faker import Faker
from djangoTask.models import Product, House, Foundation, Task
from django.db import transaction
import random
from datetime import date, timedelta

BATCH = 1000

fake = Faker()

class Command(BaseCommand):
    help = "Seed DB with products, houses, foundations, tasks"

    def handle(self, *args, **options):
        self.stdout.write("Seeding Products...")
        products = []
        for i in range(1000):
            products.append(Product(
                reference=f"PROD-{i+1:05d}",
                weight_kg=round(random.uniform(0.1, 200.0), 2),
                category=random.choice(['electrical','plumbing','heating','structural']),
                manufacturing_date=fake.date_between(start_date='-3y', end_date='today')
            ))
        Product.objects.bulk_create(products, batch_size=BATCH)

        self.stdout.write("Seeding Houses...")
        houses = [House(energy_rating=random.choice(['A+','A','B','C']), nb_rooms=random.randint(1,8), has_garden=random.choice([True,False])) for _ in range(1000)]
        House.objects.bulk_create(houses, batch_size=BATCH)

        self.stdout.write("Seeding Foundations...")
        foundations = [Foundation(depth_cm=random.randint(50,400), material=random.choice(['concrete','stone','pile']), is_certified=random.choice([True,False])) for _ in range(1000)]
        Foundation.objects.bulk_create(foundations, batch_size=BATCH)

        products = list(Product.objects.all())
        houses = list(House.objects.all())
        foundations = list(Foundation.objects.all())

        self.stdout.write("Seeding Tasks...")
        task_objs = []
        type_choices = ['installation', 'maintenance', 'quality_check', 'logistic', 'audit']
        total_tasks = 20000
        per_type = total_tasks // len(type_choices)

        for t in type_choices:
            for i in range(per_type):
                p = random.choice(products)
                if t == 'installation':
                    task_objs.append(Task(
                        type=t, product=p, house=random.choice(houses),
                        installer_name=fake.name(), scheduled_date=fake.date_between(start_date='today', end_date='+90d'), status=random.choice(['pending','done'])
                    ))
                elif t == 'maintenance':
                    task_objs.append(Task(
                        type=t, product=p, house=random.choice(houses),
                        last_maintenance_date=fake.date_between(start_date='-365d', end_date='today'),
                        issue_reported=fake.text(max_nb_chars=200), priority=random.randint(1,5)
                    ))
                elif t == 'quality_check':
                    task_objs.append(Task(
                        type=t, product=p, foundation=random.choice(foundations),
                        inspection_result=random.choice(['OK','KO']),
                        test_date=fake.date_between(start_date='-365d', end_date='today'),
                        notes=fake.text(max_nb_chars=200)
                    ))
                elif t == 'logistic':
                    task_objs.append(Task(
                        type=t, product=p,
                        warehouse_location=fake.city(), shipping_reference=fake.uuid4(),
                        planned_shipping_date=fake.date_between(start_date='+1d', end_date='+60d'),
                        quantity=random.randint(1,100)
                    ))
                elif t == 'audit':
                    task_objs.append(Task(
                        type=t, product=p, house=random.choice(houses), foundation=random.choice(foundations),
                        auditor_name=fake.name(), audit_comment=fake.text(max_nb_chars=200), audit_date=fake.date_between(start_date='-365d', end_date='today')
                    ))
            Task.objects.bulk_create(task_objs, batch_size=1000)
            task_objs = []

        self.stdout.write(self.style.SUCCESS("Seeding finished."))
