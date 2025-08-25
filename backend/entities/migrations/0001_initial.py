from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Category',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120, unique=True)),
                ('slug', models.SlugField(max_length=140, unique=True)),
                ('description', models.TextField(blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='Entity',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=200)),
                ('slug', models.SlugField(max_length=220, unique=True)),
                ('description', models.TextField(blank=True)),
                ('image', models.ImageField(blank=True, null=True, upload_to='entities/')),
                ('location', models.CharField(blank=True, max_length=200)),
                ('elo_rating', models.FloatField(default=1000.0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('category', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='entities', to='entities.category')),
                ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_entities', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-elo_rating', 'name'],
            },
        ),
        migrations.AddIndex(
            model_name='entity',
            index=models.Index(fields=['slug'], name='entities_en_slug_57f113_idx'),
        ),
        migrations.AddIndex(
            model_name='entity',
            index=models.Index(fields=['elo_rating'], name='entities_en_elo_rat_b363b2_idx'),
        ),
        migrations.CreateModel(
            name='VotePair',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('category', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='vote_pairs', to='entities.category')),
                ('left_entity', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='left_votes', to='entities.entity')),
                ('right_entity', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='right_votes', to='entities.entity')),
            ],
        ),
        migrations.AddConstraint(
            model_name='votepair',
            constraint=models.CheckConstraint(check=~models.Q(left_entity=models.F('right_entity')), name='left_not_right'),
        ),
        migrations.AddIndex(
            model_name='votepair',
            index=models.Index(fields=['category'], name='entities_vo_categor_3dcb1e_idx'),
        ),
        migrations.CreateModel(
            name='EloMatch',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('winner_rating_before', models.FloatField()),
                ('loser_rating_before', models.FloatField()),
                ('winner_rating_after', models.FloatField()),
                ('loser_rating_after', models.FloatField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('category', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='entities.category')),
                ('loser', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='losses', to='entities.entity')),
                ('voter', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
                ('winner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='wins', to='entities.entity')),
            ],
        ),
    ]

