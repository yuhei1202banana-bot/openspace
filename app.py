from flask import Flask, render_template, request, redirect, session, url_for
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = "openspace-secret-key"

# ==========================
# 多言語テキスト（en / ar / zh / vi）
# ==========================
translations = {
    "en": {
        "enter_title": "Open Space",
        "enter_country": "Country",
        "enter_language": "Language",
        "enter_button": "Enter",

        "threads_title": "Threads",
        "threads_creator": "Creator Country",
        "threads_limit": "Members",
        "threads_last": "Last message",
        "threads_none": "No messages yet",

        "create_title": "Create Thread",
        "create_name": "Title",
        "create_limit": "Member Limit",
        "create_pass": "Password (optional)",
        "create_btn": "Create",

        "join_pass": "This thread is locked.",
        "join_btn": "Enter",
        "join_error_pass": "Wrong password.",
        "join_error_limit": "Room is full.",

        "room_members": "Members",
        "room_messages": "Messages",
        "room_send": "Send",
        "room_none": "No messages yet.",
        # 入室時に自動で流すメッセージ
        "room_entered": "Welcome. You can stay quietly if you want.",
        # Helloボタン用
        "hello_wave": "is waving 👋",
        "hello_button": "👋 Say hello",
    },
    "ar": {
        "enter_title": "مساحة مفتوحة",
        "enter_country": "البلد",
        "enter_language": "اللغة",
        "enter_button": "دخول",

        "threads_title": "المواضيع",
        "threads_creator": "بلد المُنشئ",
        "threads_limit": "عدد الأعضاء",
        "threads_last": "آخر رسالة",
        "threads_none": "لا توجد رسائل بعد",

        "create_title": "إنشاء موضوع",
        "create_name": "العنوان",
        "create_limit": "عدد الأعضاء",
        "create_pass": "كلمة المرور (اختياري)",
        "create_btn": "إنشاء",

        "join_pass": "هذا الموضوع مقفل بكلمة مرور.",
        "join_btn": "دخول",
        "join_error_pass": "كلمة المرور غير صحيحة.",
        "join_error_limit": "الغرفة ممتلئة.",

        "room_members": "الأعضاء",
        "room_messages": "الرسائل",
        "room_send": "إرسال",
        "room_none": "لا توجد رسائل بعد.",
        "room_entered": "أهلاً بك. يمكنك البقاء بصمت إن أحببت.",
        "hello_wave": "يلوّح بيده 👋",
        "hello_button": "👋 قل مرحباً",
    },
    "zh": {
        "enter_title": "开放空间",
        "enter_country": "国家",
        "enter_language": "语言",
        "enter_button": "进入",

        "threads_title": "话题列表",
        "threads_creator": "创建者国家",
        "threads_limit": "成员",
        "threads_last": "最后一条消息",
        "threads_none": "暂时还没有消息",

        "create_title": "创建话题",
        "create_name": "标题",
        "create_limit": "人数上限",
        "create_pass": "密码（可选）",
        "create_btn": "创建",

        "join_pass": "该话题已加锁。",
        "join_btn": "进入",
        "join_error_pass": "密码错误。",
        "join_error_limit": "人数已满。",

        "room_members": "成员",
        "room_messages": "消息",
        "room_send": "发送",
        "room_none": "还没有消息。",
        "room_entered": "欢迎。你可以静静待着，不必说话。",
        "hello_wave": "👋 挥了挥手",
        "hello_button": "👋 打个招呼",
    },
    "vi": {
        "enter_title": "Không gian mở",
        "enter_country": "Quốc gia",
        "enter_language": "Ngôn ngữ",
        "enter_button": "Vào",

        "threads_title": "Các chủ đề",
        "threads_creator": "Quốc gia tạo phòng",
        "threads_limit": "Thành viên",
        "threads_last": "Tin nhắn cuối",
        "threads_none": "Chưa có tin nhắn",

        "create_title": "Tạo chủ đề",
        "create_name": "Tiêu đề",
        "create_limit": "Giới hạn thành viên",
        "create_pass": "Mật khẩu (tuỳ chọn)",
        "create_btn": "Tạo",

        "join_pass": "Chủ đề này có mật khẩu.",
        "join_btn": "Vào phòng",
        "join_error_pass": "Sai mật khẩu.",
        "join_error_limit": "Phòng đã đầy.",

        "room_members": "Thành viên",
        "room_messages": "Tin nhắn",
        "room_send": "Gửi",
        "room_none": "Chưa có tin nhắn.",
        "room_entered": "Chào mừng. Bạn có thể im lặng nếu muốn.",
        "hello_wave": "👋 đang vẫy tay",
        "hello_button": "👋 Chào mọi người",
    }
}

# ==========================
# ユーティリティ
# ==========================

def minutes_ago(time_str):
    dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M")
    diff = datetime.now() - dt
    mins = diff.total_seconds() / 60
    lang = session.get("lang", "en")

    if mins < 1:
        if lang == "en":
            return "Just now"
        elif lang == "ar":
            return "الآن"
        elif lang == "zh":
            return "刚刚"
        elif lang == "vi":
            return "Vừa xong"
        else:
            return "Just now"

    n = int(mins)
    if lang == "en":
        return f"{n} min ago"
    elif lang == "ar":
        return f"قبل {n} دقيقة"
    elif lang == "zh":
        return f"{n} 分钟前"
    elif lang == "vi":
        return f"{n} phút trước"
    else:
        return f"{n} min ago"

app.jinja_env.globals["minutes_ago"] = minutes_ago


def find_thread(tid):
    for t in threads:
        if t["id"] == tid:
            return t
    return None


threads = []


# ==========================
# Routes
# ==========================

@app.route("/", methods=["GET", "POST"])
def enter():
    if request.method == "POST":
        session["country"] = request.form["country"]
        session["lang"] = request.form["lang"]
        session["anon_id"] = f"User-{uuid.uuid4().hex[:6]}"
        return redirect("/space")
    return render_template("enter.html")


@app.route("/space")
def space():
    lang = session.get("lang", "en")
    texts = translations[lang]
    return render_template(
        "space.html",
        texts=texts,
        anon_id=session["anon_id"],
        country=session["country"],
        lang=lang
    )


@app.route("/threads")
def thread_list():
    lang = session.get("lang", "en")
    texts = translations[lang]
    return render_template(
        "threads.html",
        threads=threads,
        texts=texts,
        lang=lang
    )


@app.route("/create", methods=["GET", "POST"])
def create_thread():
    lang = session.get("lang", "en")
    texts = translations[lang]

    if request.method == "POST":
        title = request.form["title"]
        limit = int(request.form["limit"])
        password = request.form["password"].strip()
        if password == "":
            password = None

        new_thread = {
            "id": uuid.uuid4().hex[:6],
            "title": title,
            "limit": limit,
            "password": password,
            "creator_country": session["country"],
            "members": [],
            "messages": []
        }
        threads.append(new_thread)
        return redirect("/threads")

    return render_template("create.html", texts=texts, lang=lang)


@app.route("/thread/<tid>", methods=["GET", "POST"])
def join_thread(tid):
    lang = session.get("lang", "en")
    texts = translations[lang]

    thread = find_thread(tid)
    if thread is None:
        return "Thread not found", 404

    error = None

    if request.method == "POST":
        pw = request.form.get("password", "")
        uid = session["anon_id"]

        # パスワードチェック
        if thread["password"]:
            if pw != thread["password"]:
                error = texts["join_error_pass"]

        # 人数チェック
        if error is None:
            if len(thread["members"]) >= thread["limit"] and uid not in thread["members"]:
                error = texts["join_error_limit"]

        # OK → 入室して入室メッセージ
        if error is None:
            if uid not in thread["members"]:
                thread["members"].append(uid)
                thread["messages"].append({
                    "author": uid,
                    "country": session["country"],
                    "text": texts["room_entered"],
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
            return redirect(f"/thread/{tid}/room")

    return render_template("thread_join.html", texts=texts, thread=thread, error=error, lang=lang)


@app.route("/thread/<tid>/room", methods=["GET", "POST"])
def room(tid):
    lang = session.get("lang", "en")
    texts = translations[lang]

    thread = find_thread(tid)
    if thread is None:
        return "Thread not found", 404

    uid = session["anon_id"]

    if uid not in thread["members"]:
        return redirect(f"/thread/{tid}")

    if request.method == "POST":
        msg = request.form.get("message", "").strip()
        if msg:
            thread["messages"].append({
                "author": uid,
                "country": session["country"],
                "text": msg,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
        return redirect(f"/thread/{tid}/room")

    return render_template("thread_room.html",
                           texts=texts,
                           thread=thread,
                           lang=lang)


@app.route("/thread/<tid>/hello", methods=["POST"])
def hello(tid):
    """Helloボタン：手を振るメッセージを追加"""
    lang = session.get("lang", "en")
    texts = translations[lang]

    thread = find_thread(tid)
    if thread is None:
        return "Thread not found", 404

    uid = session["anon_id"]

    if uid not in thread["members"]:
        return redirect(f"/thread/{tid}")

    thread["messages"].append({
        "author": uid,
        "country": session["country"],
        "text": texts["hello_wave"],
        "time": datetime.now().strftime("%Y-%m-%d %H:%M")
    })

    return redirect(f"/thread/{tid}/room")


if __name__ == "__main__":
    app.run(debug=True)