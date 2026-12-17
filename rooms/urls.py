from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),

    path('login/', auth_views.LoginView.as_view(
        template_name='rooms/login.html'
    ), name='login'),

    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('dashboard/', views.dashboard, name='dashboard'),

    path('add-room/', views.add_room, name='add_room'),

    path('room/<int:room_id>/', views.room_detail, name='room_detail'),

    path('join-room/<int:room_id>/', views.join_room, name='join_room'),

    path('add-expense/<int:room_id>/', views.add_expense, name='add_expense'),

    path('calculator/<int:room_id>/', views.rent_calculator, name='calculator'),
    path('tasks/', views.household_tasks, name='household_tasks'),

    path('tasks/add/', views.add_task, name='add_task'),

    path('tasks/complete/<int:task_id>/', views.complete_task, name='complete_task'),

    path('tasks/delete/<int:task_id>/', views.delete_task, name='delete_task'),
]