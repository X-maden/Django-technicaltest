from rest_framework.test import APITestCase
from django.urls import reverse
from djangoTask.models import Product, House, Foundation, Task


class TaskAPITest(APITestCase):
    def setUp(self):
        """Set up test data for all test cases"""
        # Create products
        self.product1 = Product.objects.create(
            reference="P-1", 
            weight_kg=10, 
            category="electrical", 
            manufacturing_date="2024-01-01"
        )
        self.product2 = Product.objects.create(
            reference="P-2", 
            weight_kg=15, 
            category="mechanical", 
            manufacturing_date="2024-02-01"
        )
        
        # Create houses
        self.house1 = House.objects.create(
            energy_rating="A", 
            nb_rooms=3, 
            has_garden=False
        )
        self.house2 = House.objects.create(
            energy_rating="B", 
            nb_rooms=5, 
            has_garden=True
        )
        
        # Create foundations
        self.foundation1 = Foundation.objects.create(
            depth_cm=120, 
            material="concrete", 
            is_certified=True
        )
        self.foundation2 = Foundation.objects.create(
            depth_cm=150, 
            material="steel", 
            is_certified=False
        )
        
        # Create tasks of different types
        self.installation_task = Task.objects.create(
            type='installation', 
            product=self.product1, 
            house=self.house1, 
            installer_name="John", 
            scheduled_date="2025-01-01", 
            status="pending"
        )
        self.quality_check_task = Task.objects.create(
            type='quality_check', 
            product=self.product1, 
            foundation=self.foundation1, 
            inspection_result="OK", 
            test_date="2025-01-02"
        )
        self.maintenance_task = Task.objects.create(
            type='maintenance',
            product=self.product2,
            house=self.house2,
            last_maintenance_date="2025-01-03",
            issue_reported="Minor issue",
            priority=2
        )
        self.logistic_task = Task.objects.create(
            type='logistic',
            product=self.product2,
            warehouse_location="Warehouse A",
            shipping_reference="SHIP-001",
            planned_shipping_date="2025-01-04",
            quantity=10
        )
        self.audit_task = Task.objects.create(
            type='audit',
            product=self.product1,
            auditor_name="Jane",
            audit_comment="All checks passed",
            audit_date="2025-01-05"
        )

    def test_list_tasks(self):
        """Test listing all tasks"""
        url = reverse('tasks-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('results', response.data)
        self.assertEqual(len(response.data['results']), 5)
        
        # Check that all required fields are present
        task = response.data['results'][0]
        self.assertIn('id', task)
        self.assertIn('type', task)
        self.assertIn('created_at', task)
        self.assertIn('key_date', task)
        self.assertIn('product', task)
        self.assertIn('house', task)
        self.assertIn('foundation', task)

    def test_filter_by_type(self):
        """Test filtering tasks by type"""
        url = reverse('tasks-list') + '?type=installation'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['type'], 'InstallationTask')
        self.assertEqual(response.data['results'][0]['id'], self.installation_task.id)

    def test_filter_by_product_reference(self):
        """Test filtering tasks by product reference"""
        url = reverse('tasks-list') + f'?product__reference={self.product1.reference}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        # Product1 has 3 tasks: installation, quality_check, and audit
        self.assertEqual(len(response.data['results']), 3)
        for task in response.data['results']:
            self.assertEqual(task['product']['reference'], self.product1.reference)

    def test_filter_by_house(self):
        """Test filtering tasks by house"""
        url = reverse('tasks-list') + f'?house={self.house1.id}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['house']['id'], self.house1.id)

    def test_filter_by_foundation(self):
        """Test filtering tasks by foundation"""
        url = reverse('tasks-list') + f'?foundation={self.foundation1.id}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['foundation']['id'], self.foundation1.id)

    def test_ordering_by_created_at(self):
        """Test ordering tasks by created_at"""
        url = reverse('tasks-list') + '?ordering=created_at'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        results = response.data['results']
        # Check that results are ordered by created_at (ascending)
        created_dates = [task['created_at'] for task in results]
        self.assertEqual(created_dates, sorted(created_dates))

    def test_ordering_by_scheduled_date(self):
        """Test ordering tasks by scheduled_date"""
        url = reverse('tasks-list') + '?ordering=scheduled_date'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        # Should not raise an error even if some tasks don't have scheduled_date

    def test_ordering_descending(self):
        """Test ordering tasks in descending order"""
        url = reverse('tasks-list') + '?ordering=-created_at'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        results = response.data['results']
        created_dates = [task['created_at'] for task in results]
        self.assertEqual(created_dates, sorted(created_dates, reverse=True))

    def test_retrieve_task_detail(self):
        """Test retrieving a single task detail"""
        url = reverse('tasks-detail', kwargs={'pk': self.installation_task.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['id'], self.installation_task.id)
        self.assertEqual(response.data['type'], 'InstallationTask')
        self.assertIsNotNone(response.data['product'])
        self.assertIsNotNone(response.data['house'])
        self.assertEqual(response.data['product']['reference'], self.product1.reference)

    def test_pagination(self):
        """Test that pagination is working"""
        url = reverse('tasks-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('count', response.data)
        self.assertIn('next', response.data)
        self.assertIn('previous', response.data)
        self.assertIn('results', response.data)
        self.assertEqual(response.data['count'], 5)

    def test_key_date_property(self):
        """Test that key_date is correctly calculated for different task types"""
        from datetime import date
        
        url = reverse('tasks-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        # Find installation task (has scheduled_date)
        installation_task_data = next(
            (t for t in response.data['results'] if t['type'] == 'InstallationTask'),
            None
        )
        self.assertIsNotNone(installation_task_data)
        self.assertEqual(installation_task_data['key_date'], date(2025, 1, 1))
        
        # Find quality check task (has test_date)
        quality_task_data = next(
            (t for t in response.data['results'] if t['type'] == 'QualityCheckTask'),
            None
        )
        self.assertIsNotNone(quality_task_data)
        self.assertEqual(quality_task_data['key_date'], date(2025, 1, 2))

    def test_all_task_types_present(self):
        """Test that all task types are properly serialized"""
        url = reverse('tasks-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        task_types = [task['type'] for task in response.data['results']]
        self.assertIn('InstallationTask', task_types)
        self.assertIn('QualityCheckTask', task_types)
        self.assertIn('MaintenanceTask', task_types)
        self.assertIn('LogisticTask', task_types)
        self.assertIn('AuditTask', task_types)

    def test_product_serializer_fields(self):
        """Test that product serializer includes all required fields"""
        url = reverse('tasks-detail', kwargs={'pk': self.installation_task.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        product = response.data['product']
        self.assertIn('id', product)
        self.assertIn('reference', product)
        self.assertIn('weight_kg', product)
        self.assertIn('category', product)
        self.assertIn('manufacturing_date', product)

    def test_house_serializer_fields(self):
        """Test that house serializer includes all required fields"""
        url = reverse('tasks-detail', kwargs={'pk': self.installation_task.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        house = response.data['house']
        self.assertIn('id', house)
        self.assertIn('energy_rating', house)
        self.assertIn('nb_rooms', house)
        self.assertIn('has_garden', house)

    def test_foundation_serializer_fields(self):
        """Test that foundation serializer includes all required fields"""
        url = reverse('tasks-detail', kwargs={'pk': self.quality_check_task.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        foundation = response.data['foundation']
        self.assertIn('id', foundation)
        self.assertIn('depth_cm', foundation)
        self.assertIn('material', foundation)
        self.assertIn('is_certified', foundation)
