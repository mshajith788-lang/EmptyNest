
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction

from .models import Room, RoomMember, Expense
from .forms import RegisterForm, RoomForm, ExpenseForm
from .models import RoomPhoto
from .forms import RoomPhotoForm

# 1. HOME PAGE
def home(request):

    rooms = Room.objects.filter(
        available=True
    ).order_by('-created_at')

    category = request.GET.get('category', '')

    if category == 'high_to_low':
        rooms = rooms.order_by('-monthly_rent')

    elif category == 'low_to_high':
        rooms = rooms.order_by('monthly_rent')

    elif category == 'budget':
        rooms = rooms.filter(monthly_rent__lt=5000)

    elif category == 'premium':
        rooms = rooms.filter(monthly_rent__gte=5000)

    return render(request, 'rooms/home.html', {
        'rooms': rooms,
        'category': category
    })


# 2. USER REGISTRATION
def register(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            messages.success(
                request,
                'Registration successful!'
            )

            return redirect('dashboard')

    else:

        form = RegisterForm()

    return render(request, 'rooms/register.html', {
        'form': form
    })


# 3. USER DASHBOARD
@login_required
def dashboard(request):

    memberships = RoomMember.objects.filter(
        user=request.user
    ).select_related('room')

    posted_rooms = Room.objects.filter(
        owner=request.user
    )

    return render(request, 'rooms/dashboard.html', {
        'memberships': memberships,
        'posted_rooms': posted_rooms
    })


# 4. ADD NEW ROOM
@login_required
def add_room(request):
    if request.method == 'POST':
        form = RoomForm(request.POST)
        photo_form = RoomPhotoForm(
            request.POST,
            request.FILES
        )

        if form.is_valid() and photo_form.is_valid():
            with transaction.atomic():
                room = form.save(commit=False)
                room.owner = request.user
                room.save()

                for image in photo_form.cleaned_data['photos']:
                    RoomPhoto.objects.create(
                        room=room,
                        image=image
                    )

            messages.success(
                request,
                'Room added successfully!'
            )

            return redirect('dashboard')

    else:
        form = RoomForm()
        photo_form = RoomPhotoForm()

    return render(request, 'rooms/add_room.html', {
        'form': form,
        'photo_form': photo_form
    })

# 5. ROOM DETAILS
def room_detail(request, room_id):

    room = get_object_or_404(
        Room,
        id=room_id
    )

    is_member = False

    if request.user.is_authenticated:

        is_member = RoomMember.objects.filter(
            room=room,
            user=request.user
        ).exists()

    return render(request, 'rooms/room_detail.html', {
        'room': room,
        'is_member': is_member
    })


# 6. JOIN ROOM
@login_required
def join_room(request, room_id):

    if request.method != 'POST':

        return redirect('room_detail', room_id=room_id)

    with transaction.atomic():

        room = get_object_or_404(
            Room.objects.select_for_update(),
            id=room_id
        )

        already_joined = RoomMember.objects.filter(
            room=room,
            user=request.user
        ).exists()

        if already_joined:

            messages.info(
                request,
                'You already joined this room!'
            )

        elif not room.available:

            messages.error(
                request,
                'This room is currently unavailable.'
            )

        elif room.available_slots <= 0:

            messages.error(
                request,
                'Sorry! No available slots.'
            )

        else:

            RoomMember.objects.create(
                room=room,
                user=request.user
            )

            messages.success(
                request,
                'You joined the room successfully!'
            )

    return redirect('room_detail', room_id=room_id)


# 7. ADD ROOM EXPENSE
@login_required
def add_expense(request, room_id):

    room = get_object_or_404(
        Room,
        id=room_id
    )

    is_member = RoomMember.objects.filter(
        room=room,
        user=request.user
    ).exists()

    is_owner = room.owner == request.user

    if not (is_member or is_owner):

        messages.error(
            request,
            'You are not authorized to add expenses.'
        )

        return redirect('room_detail', room_id=room.id)

    if request.method == 'POST':

        form = ExpenseForm(request.POST)

        if form.is_valid():

            expense = form.save(commit=False)

            expense.room = room

            expense.added_by = request.user

            expense.save()

            messages.success(
                request,
                'Expense added successfully!'
            )

            return redirect('calculator', room_id=room.id)

    else:

        form = ExpenseForm()

    return render(request, 'rooms/add_room.html', {
        'form': form,
        'room': room
    })


# 8. RENT SPLITTING CALCULATOR
@login_required
def rent_calculator(request, room_id):

    room = get_object_or_404(
        Room,
        id=room_id
    )

    is_member = RoomMember.objects.filter(
        room=room,
        user=request.user
    ).exists()

    is_owner = room.owner == request.user

    if not (is_member or is_owner):

        messages.error(
            request,
            'You cannot access this room calculator.'
        )

        return redirect('room_detail', room_id=room.id)

    # Get all room members
    members = room.members.select_related(
        'user'
    )

    member_count = members.count()

    # Get all room expenses
    expenses = room.expenses.all().order_by('-month')

    # Calculate total additional expenses
    total_expenses = sum(
        (expense.amount for expense in expenses),
        Decimal('0.00')
    )

    # Calculate rent per person
    if member_count > 0:

        rent_share = (
            room.monthly_rent / member_count
        )

        expense_share = (
            total_expenses / member_count
        )

    else:

        rent_share = Decimal('0.00')

        expense_share = Decimal('0.00')

    # Total payment per person
    total_per_person = (
        rent_share + expense_share
    )

    # Dashboard data
    memberships = RoomMember.objects.filter(
        user=request.user
    )

    posted_rooms = Room.objects.filter(
        owner=request.user
    )

    return render(request, 'rooms/dashboard.html', {

        'memberships': memberships,

        'posted_rooms': posted_rooms,

        'calculator_room': room,

        'members': members,

        'expenses': expenses,

        'total_expenses': total_expenses,

        'rent_share': rent_share,

        'expense_share': expense_share,

        'total_per_person': total_per_person,

    })


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Q
from .models import HouseholdTask
from .forms import HouseholdTaskForm


@login_required
def household_tasks(request):

    tasks = HouseholdTask.objects.filter(
        Q(created_by=request.user) |
        Q(assigned_to=request.user)
    ).order_by('completed', 'due_date')

    context = {
        'tasks': tasks,
        'total_tasks': tasks.count(),
        'pending_tasks': tasks.filter(completed=False).count(),
        'completed_tasks': tasks.filter(completed=True).count(),
    }

    return render(request, 'rooms/tasks.html', context)


@login_required
def add_task(request):

    if request.method == 'POST':
        form = HouseholdTaskForm(request.POST)

        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()

            return redirect('household_tasks')

    else:
        form = HouseholdTaskForm()

    return render(
        request,
        'rooms/add_task.html',
        {'form': form}
    )


@login_required
@require_POST
def complete_task(request, task_id):

    task = get_object_or_404(
        HouseholdTask.objects.filter(
            Q(created_by=request.user) |
            Q(assigned_to=request.user)
        ),
        id=task_id
    )

    task.completed = not task.completed
    task.save()

    return redirect('household_tasks')


@login_required
@require_POST
def delete_task(request, task_id):

    task = get_object_or_404(
        HouseholdTask,
        id=task_id,
        created_by=request.user
    )

    task.delete()

    return redirect('household_tasks')