
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from apps.members.forms import MemberForm
from apps.members.models import Member
from apps.members.services.member_service import MemberService


def member_list(request):
    search_query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    members = MemberService.get_members(
        search_query=search_query,
        status=status or None,
    )

    paginator = Paginator(members, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "search_query": search_query,
        "selected_status": status,
        "statistics": MemberService.get_member_statistics(),
    }

    return render(request, "members/member_list.html", context)


def member_detail(request, pk):
    member = get_object_or_404(
        MemberService.get_member_by_id(pk)
    )

    return render(
        request,
        "members/member_detail.html",
        {"member": member},
    )


def member_create(request):
    if request.method == "POST":
        form = MemberForm(request.POST)

        if form.is_valid():
            member = form.save()
            messages.success(request, "Member created successfully.")
            return redirect("members:member_detail", pk=member.pk)
    else:
        form = MemberForm()

    return render(request, "members/member_form.html", {"form": form})


def member_update(request, pk):
    member = get_object_or_404(Member, pk=pk)

    if request.method == "POST":
        form = MemberForm(request.POST, instance=member)

        if form.is_valid():
            member = form.save()
            messages.success(request, "Member updated successfully.")
            return redirect("members:member_detail", pk=member.pk)
    else:
        form = MemberForm(instance=member)

    return render(
        request,
        "members/member_form.html",
        {"form": form, "member": member},
    )
