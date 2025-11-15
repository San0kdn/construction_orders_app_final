from datetime import date, timedelta

from app import app, db, Contractor, Project, Order


# Скрипт ініціалізації бази даних.
# Запускається один раз (або при потребі перезаписати демо-дані):
# python db_init.py
with app.app_context():
    db.drop_all()
    db.create_all()

    c1 = Contractor(
        name="ТОВ Буд-Майстер",
        phone="+380441234567",
        email="info@budmaster.ua",
        notes="Надійний партнер",
    )
    c2 = Contractor(
        name="ПП Моноліт",
        phone="+380671112233",
        email="office@monolit.ua",
        notes="Спеціалізація: монолітні роботи",
    )

    p1 = Project(
        name="ЖК Сонячний",
        address="м. Київ, вул. Хрещатик, 1",
        description="Новобудова, секція А",
    )
    p2 = Project(
        name="БЦ Риверсайд",
        address="м. Київ, Набережна 10",
        description="Реконструкція фасаду",
    )

    db.session.add_all([c1, c2, p1, p2])
    db.session.commit()

    o1 = Order(
        code="ORD-001",
        title="Фундаментні роботи",
        status="В роботі",
        amount=250000.00,
        date_received=date.today() - timedelta(days=20),
        deadline=date.today() + timedelta(days=10),
        contractor_id=c1.id,
        project_id=p1.id,
        description="Підготовка котловану, армування, бетонування.",
    )
    o2 = Order(
        code="ORD-002",
        title="Оздоблення входу",
        status="Прийнято",
        amount=75000.00,
        date_received=date.today() - timedelta(days=5),
        deadline=date.today() + timedelta(days=25),
        contractor_id=c2.id,
        project_id=p2.id,
        description="Декоративна плитка, зовнішнє освітлення.",
    )

    db.session.add_all([o1, o2])
    db.session.commit()

    print("Базу даних ініціалізовано з демо-даними.")