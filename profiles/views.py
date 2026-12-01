from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ProfileForm
from .models import Profile, photo_key
from .s3 import UploadError, presigned_url, upload_photo, validate_upload


def index(request):
    profiles = []
    for profile in Profile.objects.all():
        url = None
        expired = False
        if profile.photo_key:
            try:
                url = presigned_url(profile.photo_key)
            except UploadError:
                expired = True
        profiles.append({"obj": profile, "url": url, "expired": expired})

    return render(request, "profiles/index.html", {"profiles": profiles, "form": ProfileForm()})


def upload(request):
    if request.method != "POST":
        return redirect("index")
    form = ProfileForm(request.POST, request.FILES)
    if not form.is_valid():
        for error in form.errors.values():
            messages.error(request, " ".join(error))
        return redirect("index")

    uploaded = form.cleaned_data["photo"]
    try:
        validate_upload(uploaded)
        key = photo_key(None, uploaded.name)
        upload_photo(uploaded, key)
    except UploadError as exc:
        messages.error(request, str(exc))
        return redirect("index")

    Profile.objects.create(
        display_name=form.cleaned_data["display_name"],
        photo_key=key,
        photo_content_type=uploaded.content_type,
        photo_bytes=uploaded.size,
    )
    messages.success(request, f"Uploaded {uploaded.name} to S3.")
    return redirect("index")