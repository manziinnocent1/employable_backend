#!/usr/bin/env python
"""
Initialization script to populate initial data in the database.
Run this after migrations: python manage.py shell < init_data.py
"""

from django.contrib.auth import get_user_model
from core.models import Skill

User = get_user_model()

# Common skills across different categories
SKILLS_DATA = {
    'Programming': [
        'Python', 'JavaScript', 'Java', 'C++', 'C#', 'PHP', 'Ruby',
        'Go', 'Rust', 'TypeScript', 'Kotlin', 'Swift', 'Objective-C'
    ],
    'Web Development': [
        'HTML', 'CSS', 'React', 'Vue.js', 'Angular', 'Django',
        'Flask', 'Express.js', 'Node.js', 'Next.js', 'Svelte'
    ],
    'Mobile Development': [
        'React Native', 'Flutter', 'Swift', 'Kotlin', 'Xamarin',
        'Ionic', 'NativeScript'
    ],
    'Database': [
        'PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'Elasticsearch',
        'Firebase', 'DynamoDB', 'Oracle', 'SQL Server'
    ],
    'Cloud & DevOps': [
        'AWS', 'Azure', 'Google Cloud', 'Docker', 'Kubernetes',
        'Jenkins', 'GitLab CI', 'GitHub Actions', 'Terraform', 'Ansible'
    ],
    'Data Science': [
        'Machine Learning', 'TensorFlow', 'PyTorch', 'Scikit-learn',
        'Pandas', 'NumPy', 'Data Analysis', 'Statistics'
    ],
    'Tools & Technologies': [
        'Git', 'GitHub', 'GitLab', 'Jira', 'Figma', 'Adobe XD',
        'Postman', 'GraphQL', 'REST API', 'Linux'
    ],
    'Soft Skills': [
        'Communication', 'Leadership', 'Problem Solving', 'Team Work',
        'Project Management', 'Agile', 'Scrum', 'Mentoring'
    ]
}

def create_skills():
    """Create all skills in the database"""
    print("Creating skills...")
    created_count = 0
    
    for category, skill_names in SKILLS_DATA.items():
        for skill_name in skill_names:
            skill, created = Skill.objects.get_or_create(
                name=skill_name,
                defaults={'category': category}
            )
            if created:
                created_count += 1
                print(f"  ✓ Created skill: {skill_name} ({category})")
    
    print(f"\nTotal skills created: {created_count}")
    print(f"Total skills in database: {Skill.objects.count()}")

def create_test_users():
    """Create test users for different roles"""
    print("\n\nCreating test users...")
    
    test_users = [
        {
            'username': 'jobseeker1',
            'email': 'jobseeker1@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'role': 'jobseeker',
            'password': 'testpass123'
        },
        {
            'username': 'employer1',
            'email': 'employer1@example.com',
            'first_name': 'Jane',
            'last_name': 'Smith',
            'role': 'employer',
            'password': 'testpass123'
        },
        {
            'username': 'admin_user',
            'email': 'admin@example.com',
            'first_name': 'Admin',
            'last_name': 'User',
            'role': 'admin',
            'password': 'testpass123'
        }
    ]
    
    for user_data in test_users:
        password = user_data.pop('password')
        user, created = User.objects.get_or_create(
            username=user_data['username'],
            defaults=user_data
        )
        
        if created:
            user.set_password(password)
            user.save()
            print(f"  ✓ Created user: {user.username} ({user.role})")
        else:
            print(f"  - User already exists: {user.username}")
    
    print(f"\nTotal users in database: {User.objects.count()}")

if __name__ == '__main__':
    print("=" * 50)
    print("Employable Backend - Database Initialization")
    print("=" * 50)
    
    create_skills()
    create_test_users()
    
    print("\n" + "=" * 50)
    print("✓ Initialization complete!")
    print("=" * 50)
    print("\nTest credentials:")
    print("  Jobseeker: jobseeker1 / testpass123")
    print("  Employer: employer1 / testpass123")
    print("  Admin: admin_user / testpass123")
