from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, nom, prenom, password=None, role='STUDENT'):
        if not email:
            raise ValueError("L'adresse email est obligatoire")
        
        # 1. Normalize el email (i-rad el hrouf sghira ba3d el @)
        email = self.normalize_email(email)
        
        # 2. Creer l'objet user
        user = self.model(
            email=email, 
            nom=nom, 
            prenom=prenom, 
            role=role
        )
        
        # 3. Hashi el password (mayet-sajelch plain text)
        user.set_password(password)
        
        # 4. Save fel DB
        user.save(using=self._db)
        return user

    def create_superuser(self, email, nom, prenom, password=None):
        # El superuser dima ADMIN
        user = self.create_user(
            email=email,
            nom=nom,
            prenom=prenom,
            password=password,
            role='ADMIN'
        )
        return user


class User(AbstractBaseUser):
    last_login = None
    nom = models.CharField(max_length=100, null=True)
    prenom = models.CharField(max_length=100, null=True)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=10, null=True)
    email = models.EmailField(max_length=255, null=True, unique=True)
    phone = models.CharField(max_length=20, null=True, unique=True)
    photo_profil = models.CharField(max_length=255, null=True)
    facebook = models.CharField(max_length=255, null=True, blank=True)
    instagram = models.CharField(max_length=255, null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']
    objects = UserManager()

    class Meta:
        db_table = 'users'
        managed = False

    def __str__(self): return self.nom or ''

    @property
    def is_active(self): return True
    @property
    def is_staff(self): return self.role == 'ADMIN'
    @property
    def is_superuser(self): return self.role == 'ADMIN'
    def has_perm(self, perm, obj=None): return self.role == 'ADMIN'
    def has_module_perms(self, app_label): return self.role == 'ADMIN'


class Student(models.Model):
    id = models.OneToOneField(
        User, on_delete=models.CASCADE,
        primary_key=True, db_column='id'
    )
    niveau = models.IntegerField(null=True)
    pointsTotal = models.IntegerField(default=0)

    class Meta:
        db_table = 'student'
        managed = False


class Notification(models.Model):
    message = models.TextField(null=True)
    type = models.CharField(max_length=50, null=True)
    lu = models.BooleanField(default=False)
    date = models.DateTimeField(auto_now_add=True)
    users = models.ForeignKey(
        User, on_delete=models.CASCADE, db_column='users_id'
    )

    class Meta:
        db_table = 'notification'
        managed = False
        ordering = ['-date']


class Badge(models.Model):
    nom = models.CharField(max_length=100, null=True)
    description = models.TextField(null=True)
    conditionPoints = models.IntegerField(null=True)

    class Meta:
        db_table = 'badge'
        managed = False


class StudentBadge(models.Model):
    dateObtention = models.DateTimeField(auto_now_add=True)
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, db_column='student_id'
    )
    badge = models.ForeignKey(
        Badge, on_delete=models.CASCADE, db_column='badge_id'
    )

    class Meta:
        db_table = 'studentbadge'
        managed = False


class Category(models.Model):
    nom = models.CharField(max_length=100, null=True)
    description = models.TextField(null=True)

    class Meta:
        db_table = 'category'
        managed = False

    def __str__(self): return self.nom or ''


class Quiz(models.Model):
    titre = models.CharField(max_length=255, null=True)
    description = models.TextField(null=True)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL,
        null=True, db_column='category_id'
    )

    class Meta:
        db_table = 'quiz'
        managed = False

    def __str__(self): return self.titre or ''


class Score(models.Model):
    valeur = models.IntegerField(null=True)
    date = models.DateTimeField(auto_now_add=True)
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, db_column='student_id'
    )
    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE, db_column='quiz_id'
    )

    class Meta:
        db_table = 'score'
        managed = False
        ordering = ['-date']