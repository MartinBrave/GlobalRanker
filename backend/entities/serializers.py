from rest_framework import serializers
from django.db.models import Avg
from .models import Category, Entity, Comment


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description"]


class EntityListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    image_url = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Entity
        fields = [
            "id",
            "name",
            "slug",
            "category",
            "description",
            "image",
            "image_url",
            "location",
            "elo_rating",
            "average_rating",
        ]

    def get_image_url(self, obj: Entity) -> str:
        try:
            if obj.image:
                request = self.context.get('request')
                url = obj.image.url
                if request is not None and url.startswith('/'):
                    return request.build_absolute_uri(url)
                return url
        except Exception:
            pass
        # Fallback placeholder based on slug
        seed = getattr(obj, 'slug', 'entity')
        return f"https://picsum.photos/seed/{seed}/800/600"

    def get_average_rating(self, obj: Entity):
        agg = obj.comments.aggregate(avg=Avg('rating'))
        return round(float(agg['avg'] or 0.0), 1)


class EntityDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    comments_count = serializers.IntegerField(source='comments.count', read_only=True)
    image_url = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Entity
        fields = EntityListSerializer.Meta.fields + ["comments_count", "image_url", "average_rating"]

    def get_image_url(self, obj: Entity) -> str:
        return EntityListSerializer(context=self.context).get_image_url(obj)

    def get_average_rating(self, obj: Entity):
        return EntityListSerializer(context=self.context).get_average_rating(obj)


class CommentSerializer(serializers.ModelSerializer):
    user_display = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "user_display", "text", "rating", "created_at"]

