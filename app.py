from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from datetime import datetime
import csv
import io

from config import Config

app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)


class Contractor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    phone = db.Column(db.String(50))
    email = db.Column(db.String(120))
    notes = db.Column(db.Text)

    def __repr__(self):
        return f"<Contractor {self.name}>"


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, unique=True)
    address = db.Column(db.String(255))
    description = db.Column(db.Text)

    def __repr__(self):
        return f"<Project {self.name}>"


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), nullable=False, unique=True)
    title = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="Прийнято")
    amount = db.Column(db.Float, default=0.0)
    date_received = db.Column(db.Date)
    deadline = db.Column(db.Date)
    description = db.Column(db.Text)

    contractor_id = db.Column(db.Integer, db.ForeignKey("contractor.id"))
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"))

    contractor = db.relationship("Contractor", backref=db.backref("orders", lazy=True))
    project = db.relationship("Project", backref=db.backref("orders", lazy=True))

    def __repr__(self):
        return f"<Order {self.code}>"


def parse_date(value: str):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


@app.route("/")
def dashboard():
    total_orders = Order.query.count()
    total_amount = db.session.query(func.coalesce(func.sum(Order.amount), 0)).scalar()
    by_status = (
        db.session.query(
            Order.status,
            func.count(Order.id),
            func.coalesce(func.sum(Order.amount), 0.0),
        )
        .group_by(Order.status)
        .all()
    )
    latest = Order.query.order_by(Order.id.desc()).limit(10).all()
    return render_template(
        "dashboard.html",
        total_orders=total_orders,
        total_amount=total_amount,
        by_status=by_status,
        latest=latest,
    )


@app.route("/contractors")
def contractors_list():
    q = request.args.get("q", "").strip()
    contractors = Contractor.query
    if q:
        like = f"%{q}%"
        contractors = contractors.filter(
            (Contractor.name.ilike(like))
            | (Contractor.phone.ilike(like))
            | (Contractor.email.ilike(like))
        )
    contractors = contractors.order_by(Contractor.name.asc()).all()
    return render_template("contractors.html", contractors=contractors, q=q)


@app.route("/contractors/new", methods=["GET", "POST"])
def contractors_new():
    if request.method == "POST":
        name = request.form["name"].strip()
        if not name:
            flash("Назва підрядника обовʼязкова", "error")
            return redirect(url_for("contractors_new"))
        c = Contractor(
            name=name,
            phone=request.form.get("phone", "").strip(),
            email=request.form.get("email", "").strip(),
            notes=request.form.get("notes", "").strip(),
        )
        db.session.add(c)
        db.session.commit()
        flash("Підрядника додано", "success")
        return redirect(url_for("contractors_list"))
    return render_template("contractor_form.html", contractor=None)


@app.route("/contractors/<int:cid>/edit", methods=["GET", "POST"])
def contractors_edit(cid):
    c = Contractor.query.get_or_404(cid)
    if request.method == "POST":
        c.name = request.form["name"].strip()
        c.phone = request.form.get("phone", "").strip()
        c.email = request.form.get("email", "").strip()
        c.notes = request.form.get("notes", "").strip()
        db.session.commit()
        flash("Зміни збережено", "success")
        return redirect(url_for("contractors_list"))
    return render_template("contractor_form.html", contractor=c)


@app.route("/contractors/<int:cid>/delete", methods=["POST"])
def contractors_delete(cid):
    c = Contractor.query.get_or_404(cid)
    db.session.delete(c)
    db.session.commit()
    flash("Підрядника видалено", "success")
    return redirect(url_for("contractors_list"))


@app.route("/projects")
def projects_list():
    q = request.args.get("q", "").strip()
    projects = Project.query
    if q:
        like = f"%{q}%"
        projects = projects.filter(
            (Project.name.ilike(like)) | (Project.address.ilike(like))
        )
    projects = projects.order_by(Project.name.asc()).all()
    return render_template("projects.html", projects=projects, q=q)


@app.route("/projects/new", methods=["GET", "POST"])
def projects_new():
    if request.method == "POST":
        name = request.form["name"].strip()
        if not name:
            flash("Назва проєкту обовʼязкова", "error")
            return redirect(url_for("projects_new"))
        p = Project(
            name=name,
            address=request.form.get("address", "").strip(),
            description=request.form.get("description", "").strip(),
        )
        db.session.add(p)
        db.session.commit()
        flash("Проєкт додано", "success")
        return redirect(url_for("projects_list"))
    return render_template("project_form.html", project=None)


@app.route("/projects/<int:pid>/edit", methods=["GET", "POST"])
def projects_edit(pid):
    p = Project.query.get_or_404(pid)
    if request.method == "POST":
        p.name = request.form["name"].strip()
        p.address = request.form.get("address", "").strip()
        p.description = request.form.get("description", "").strip()
        db.session.commit()
        flash("Зміни збережено", "success")
        return redirect(url_for("projects_list"))
    return render_template("project_form.html", project=p)


@app.route("/projects/<int:pid>/delete", methods=["POST"])
def projects_delete(pid):
    p = Project.query.get_or_404(pid)
    db.session.delete(p)
    db.session.commit()
    flash("Проєкт видалено", "success")
    return redirect(url_for("projects_list"))


@app.route("/orders")
def orders_list():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    contractor_id = request.args.get("contractor_id", "")
    project_id = request.args.get("project_id", "")

    orders = Order.query
    if q:
        like = f"%{q}%"
        orders = orders.filter(
            (Order.code.ilike(like))
            | (Order.title.ilike(like))
            | (Order.description.ilike(like))
        )
    if status:
        orders = orders.filter(Order.status == status)
    if contractor_id:
        orders = orders.filter(Order.contractor_id == int(contractor_id))
    if project_id:
        orders = orders.filter(Order.project_id == int(project_id))

    orders = orders.order_by(Order.id.desc()).all()
    contractors = Contractor.query.order_by(Contractor.name.asc()).all()
    projects = Project.query.order_by(Project.name.asc()).all()
    return render_template(
        "orders.html",
        orders=orders,
        q=q,
        status=status,
        contractor_id=contractor_id,
        project_id=project_id,
        contractors=contractors,
        projects=projects,
    )


@app.route("/orders/new", methods=["GET", "POST"])
def orders_new():
    contractors = Contractor.query.order_by(Contractor.name.asc()).all()
    projects = Project.query.order_by(Project.name.asc()).all()
    if request.method == "POST":
        code = request.form["code"].strip()
        title = request.form["title"].strip()
        status = request.form.get("status", "Прийнято")
        amount = float(request.form.get("amount") or 0)
        date_received = parse_date(request.form.get("date_received"))
        deadline = parse_date(request.form.get("deadline"))
        contractor_id = int(request.form.get("contractor_id") or 0) or None
        project_id = int(request.form.get("project_id") or 0) or None
        description = request.form.get("description", "").strip()

        if not code or not title:
            flash("Код і назва замовлення обовʼязкові", "error")
            return redirect(url_for("orders_new"))

        o = Order(
            code=code,
            title=title,
            status=status,
            amount=amount,
            date_received=date_received,
            deadline=deadline,
            contractor_id=contractor_id,
            project_id=project_id,
            description=description,
        )
        db.session.add(o)
        db.session.commit()
        flash("Замовлення створено", "success")
        return redirect(url_for("orders_list"))
    return render_template(
        "order_form.html", order=None, contractors=contractors, projects=projects
    )


@app.route("/orders/<int:oid>/edit", methods=["GET", "POST"])
def orders_edit(oid):
    order = Order.query.get_or_404(oid)
    contractors = Contractor.query.order_by(Contractor.name.asc()).all()
    projects = Project.query.order_by(Project.name.asc()).all()
    if request.method == "POST":
        order.code = request.form["code"].strip()
        order.title = request.form["title"].strip()
        order.status = request.form.get("status", "Прийнято")
        order.amount = float(request.form.get("amount") or 0)
        order.date_received = parse_date(request.form.get("date_received"))
        order.deadline = parse_date(request.form.get("deadline"))
        order.contractor_id = int(request.form.get("contractor_id") or 0) or None
        order.project_id = int(request.form.get("project_id") or 0) or None
        order.description = request.form.get("description", "").strip()
        db.session.commit()
        flash("Зміни збережено", "success")
        return redirect(url_for("orders_list"))
    return render_template(
        "order_form.html",
        order=order,
        contractors=contractors,
        projects=projects,
    )


@app.route("/orders/<int:oid>/delete", methods=["POST"])
def orders_delete(oid):
    order = Order.query.get_or_404(oid)
    db.session.delete(order)
    db.session.commit()
    flash("Замовлення видалено", "success")
    return redirect(url_for("orders_list"))


@app.route("/orders/export.csv")
def orders_export():
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        [
            "id",
            "code",
            "title",
            "status",
            "amount",
            "date_received",
            "deadline",
            "contractor",
            "project",
            "description",
        ]
    )
    for o in Order.query.order_by(Order.id.asc()).all():
        writer.writerow(
            [
                o.id,
                o.code,
                o.title,
                o.status,
                o.amount,
                o.date_received.isoformat() if o.date_received else "",
                o.deadline.isoformat() if o.deadline else "",
                o.contractor.name if o.contractor else "",
                o.project.name if o.project else "",
                (o.description or "").replace("\n", " "),
            ]
        )
    mem = io.BytesIO(output.getvalue().encode("utf-8-sig"))
    mem.seek(0)
    return send_file(
        mem,
        mimetype="text/csv",
        as_attachment=True,
        download_name="orders.csv",
    )


@app.route("/reports")
def reports():
    by_status = (
        db.session.query(
            Order.status,
            func.coalesce(func.sum(Order.amount), 0.0),
        )
        .group_by(Order.status)
        .all()
    )

    year = datetime.today().year
    monthly = (
        db.session.query(
            func.strftime("%m", Order.date_received),
            func.coalesce(func.sum(Order.amount), 0.0),
        )
        .filter(func.strftime("%Y", Order.date_received) == str(year))
        .group_by(func.strftime("%m", Order.date_received))
        .order_by(func.strftime("%m", Order.date_received))
        .all()
    )

    months = [f"{i:02d}" for i in range(1, 13)]
    monthly_map = {m: 0.0 for m in months}
    for m, s in monthly:
        monthly_map[m] = s

    return render_template(
        "reports.html", by_status=by_status, monthly=monthly_map, year=year
    )


if __name__ == "__main__":
    app.run(debug=True)