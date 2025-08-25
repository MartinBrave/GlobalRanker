from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True)
    description = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.name


class Entity(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='entities')
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='entities/', blank=True, null=True)
    location = models.CharField(max_length=200, blank=True)
    elo_rating = models.FloatField(default=1000.0)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_entities')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['elo_rating']),
        ]
        ordering = ['-elo_rating', 'name']

    def __str__(self) -> str:
        return f"{self.name} ({self.category.name})"


class Comment(models.Model):
    entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    rating = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.user.username} on {self.entity.name}: {self.rating}"


class VotePair(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='vote_pairs')
    left_entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='left_votes')
    right_entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='right_votes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['category']),
        ]
        constraints = [
            models.CheckConstraint(check=~models.Q(left_entity=models.F('right_entity')), name='left_not_right'),
        ]


class EloMatch(models.Model):
    voter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    winner = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='wins')
    loser = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='losses')
    winner_rating_before = models.FloatField()
    loser_rating_before = models.FloatField()
    winner_rating_after = models.FloatField()
    loser_rating_after = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)


# Create your models here.
