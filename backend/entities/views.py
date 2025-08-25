from django.db.models import Q
from rest_framework import generics, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
import json
from .models import Category, Entity, Comment, EloMatch
from .serializers import (
    CategorySerializer,
    EntityListSerializer,
    EntityDetailSerializer,
    CommentSerializer,
)


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.all().order_by('name')


class EntityListView(generics.ListAPIView):
    serializer_class = EntityListSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "description", "location", "category__name"]
    ordering_fields = ["elo_rating", "name", "created_at"]

    def get_queryset(self):
        qs = Entity.objects.select_related('category').all()
        category_slug = self.request.query_params.get('category')
        location = self.request.query_params.get('location')
        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        if location:
            qs = qs.filter(location__icontains=location)
        return qs


class EntityDetailView(generics.RetrieveAPIView):
    queryset = Entity.objects.select_related('category').all()
    serializer_class = EntityDetailSerializer
    lookup_field = 'slug'


class EntityCommentsView(generics.ListAPIView):
    serializer_class = CommentSerializer

    def get_queryset(self):
        entity_slug = self.kwargs.get('slug')
        return Comment.objects.filter(entity__slug=entity_slug).select_related('user')


@api_view(['GET'])
def random_duel(request):
    category_slug = request.query_params.get('category')
    filters_q = Q()
    if category_slug:
        filters_q &= Q(category__slug=category_slug)
        entities_qs = Entity.objects.filter(filters_q)
    else:
        # Ensure we always pick two from the SAME random category
        from .models import Category
        cat = Category.objects.filter(entities__isnull=False).distinct().order_by('?').first()
        if not cat:
            return Response({"pair": []})
        entities_qs = Entity.objects.filter(category=cat)

    entities = list(entities_qs.order_by('?')[:2])
    if len(entities) < 2:
        return Response({"pair": []})
    data = EntityListSerializer(entities, many=True).data
    return Response({"pair": data})

@api_view(['POST'])
def submit_duel(request):
    """Update Elo ratings given winner and loser entity IDs.

    Expected payload: {"winner_id": number, "loser_id": number}
    Optionally include "category" (slug) to constrain, but we infer from winner.
    """
    # Be tolerant to different content types and clients
    winner_id = request.data.get('winner_id') if hasattr(request, 'data') else None
    loser_id = request.data.get('loser_id') if hasattr(request, 'data') else None
    if not winner_id or not loser_id:
        # Try common alternative keys
        winner_id = winner_id or request.data.get('winner') if hasattr(request, 'data') else None
        loser_id = loser_id or request.data.get('loser') if hasattr(request, 'data') else None
    if not winner_id or not loser_id:
        # Try JSON-parsing raw body as last resort
        try:
            raw = request.body.decode('utf-8')
            if raw:
                payload = json.loads(raw)
                winner_id = winner_id or payload.get('winner_id') or payload.get('winner')
                loser_id = loser_id or payload.get('loser_id') or payload.get('loser')
        except Exception:
            pass
    if not winner_id or not loser_id:
        return Response({"detail": "winner_id and loser_id are required"}, status=status.HTTP_400_BAD_REQUEST)

    if str(winner_id) == str(loser_id):
        return Response({"detail": "winner and loser must be different"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        winner = Entity.objects.select_related('category').get(id=winner_id)
        loser = Entity.objects.select_related('category').get(id=loser_id)
    except Entity.DoesNotExist:
        return Response({"detail": "Entity not found"}, status=status.HTTP_404_NOT_FOUND)

    # Ensure same category
    if winner.category_id != loser.category_id:
        return Response({"detail": "Entities must be in the same category"}, status=status.HTTP_400_BAD_REQUEST)

    # Elo calculation
    k_factor = 32.0
    rw_before = float(winner.elo_rating)
    rl_before = float(loser.elo_rating)
    expected_w = 1.0 / (1.0 + 10 ** ((rl_before - rw_before) / 400.0))
    expected_l = 1.0 - expected_w
    rw_after = rw_before + k_factor * (1.0 - expected_w)
    rl_after = rl_before + k_factor * (0.0 - expected_l)

    winner.elo_rating = rw_after
    loser.elo_rating = rl_after
    winner.save(update_fields=["elo_rating"]) 
    loser.save(update_fields=["elo_rating"]) 

    EloMatch.objects.create(
        voter=request.user if request.user and request.user.is_authenticated else None,
        category=winner.category,
        winner=winner,
        loser=loser,
        winner_rating_before=rw_before,
        loser_rating_before=rl_before,
        winner_rating_after=rw_after,
        loser_rating_after=rl_after,
    )

    return Response({
        "winner": EntityDetailSerializer(winner).data,
        "loser": EntityDetailSerializer(loser).data,
    })

# Create your views here.
