from django.urls import path
from .views import (
    CategoryListView,
    EntityListView,
    EntityDetailView,
    EntityCommentsView,
    random_duel,
    submit_duel,
)


urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('entities/', EntityListView.as_view(), name='entity-list'),
    path('entities/<slug:slug>/', EntityDetailView.as_view(), name='entity-detail'),
    path('entities/<slug:slug>/comments/', EntityCommentsView.as_view(), name='entity-comments'),
    path('duel/', random_duel, name='random-duel'),
    path('duel/submit/', submit_duel, name='submit-duel'),
]

