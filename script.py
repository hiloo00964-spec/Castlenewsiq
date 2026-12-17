def instagram_request(
    method,
    endpoint,
    **kwargs,
):
    """
    طلب مستقل إلى Instagram API.
    يدعم توكن EAA (عبر graph.facebook.com) وتوكن IG (عبر graph.instagram.com).
    """
    if not IG_ACCESS_TOKEN:
        print(
            "⚠️ Instagram: "
            "IG_ACCESS_TOKEN غير موجود."
        )
        return None

    base = (
        "https://graph.facebook.com/v23.0/"
        if IG_ACCESS_TOKEN.startswith("EAA")
        else "https://graph.instagram.com/v23.0/"
    )
    url = f"{base}{endpoint.lstrip('/')}"

    headers = kwargs.pop(
        "headers",
        {},
    )

    headers["Authorization"] = (
        f"Bearer {IG_ACCESS_TOKEN}"
    )

    try:
        return requests.request(
            method,
            url,
            headers=headers,
            timeout=120,
            **kwargs,
        )
    except Exception as e:
        print(
            f"⚠️ Instagram Connection Error: {e}"
        )
        return None


def test_instagram_token():
    """
    التحقق من Instagram Token واستخراج IG User ID تلقائيًا.
    """
    global IG_USER_ID

    if not IG_ACCESS_TOKEN:
        print(
            "⚠️ Instagram: "
            "IG_ACCESS_TOKEN غير موجود."
        )
        return False

    print(
        "🔎 Instagram: فحص Access Token..."
    )

    # إذا كان التوكن من نوع EAA (فيسبوك)، نستخدم IG_USER_ID أو نجلبه من الصفحة
    if IG_ACCESS_TOKEN.startswith("EAA"):
        if not IG_USER_ID and FB_PAGE_ID:
            r_page = instagram_request(
                "GET",
                FB_PAGE_ID,
                params={"fields": "instagram_business_account"},
            )
            if r_page is not None and r_page.status_code == 200:
                ig_acc = r_page.json().get("instagram_business_account") or {}
                if ig_acc.get("id"):
                    IG_USER_ID = str(ig_acc["id"])

        if not IG_USER_ID:
            print(
                "❌ Instagram: لم يتم العثور على IG_USER_ID. "
                "تأكد أن صفحة فيسبوك مربوطة بحساب إنستغرام أو أضف IG_USER_ID في Secrets."
            )
            return False

        r = instagram_request(
            "GET",
            IG_USER_ID,
            params={"fields": "id,username"},
        )
    else:
        r = instagram_request(
            "GET",
            "me",
            params={"fields": "id,username"},
        )

    if r is None:
        return False

    print(
        f"🔎 Instagram Token Status: "
        f"{r.status_code}"
    )

    if r.status_code != 200:
        print(
            "❌ Instagram Token Error: "
            f"{r.text[:1000]}"
        )
        return False

    try:
        data = r.json()
    except Exception:
        print(
            "❌ Instagram: تعذر قراءة استجابة Meta."
        )
        return False

    detected_id = data.get("id")
    username = data.get("username")

    if not detected_id:
        print(
            "❌ Instagram: Meta لم ترجع User ID."
        )
        print(f"📋 Response: {data}")
        return False

    IG_USER_ID = str(detected_id)

    print("✅ Instagram Token صالح.")
    print(
        f"👤 Instagram Username: "
        f"{username or 'غير متوفر'}"
    )
    print(
        f"🆔 Instagram User ID: "
        f"{IG_USER_ID}"
    )

    return True
