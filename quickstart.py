from sqlalchemy import Sequence, func, text

import sqlalchemy

print(sqlalchemy.__version__)

from sqlalchemy import create_engine

engine = create_engine("sqlite:///:memory:", echo=True)

from sqlalchemy.orm import declarative_base, query

Base = declarative_base()

from sqlalchemy import Column, Integer, String

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, Sequence("user_id_seq"), primary_key=True)
    name = Column(String(50))
    fullname = Column(String(50))
    nickname = Column(String(50))

    def __repr__(self):
        return "<User(name='%s', fullname='%s', nickname='%s')>" % (
            self.name,
            self.fullname,
            self.nickname,
        )

print(repr(User.__table__))

Base.metadata.create_all(engine)

ed_user = User(name="ed", fullname="Ed Jones", nickname="edsnickname")

print(ed_user.name)

print(ed_user.nickname)

print(str(ed_user.id))

from sqlalchemy.orm import sessionmaker

Session = sessionmaker(bind=engine)
Session = sessionmaker()
Session.configure(bind=engine)
session = Session()

ed_user = User(name="ed", fullname="Ed Jones", nickname="edsnickname")
session.add(ed_user)

our_user = session.query(User).filter_by(name="ed").first()
print(our_user)

print(ed_user is our_user)

session.add_all(
    [
        User(name="wendy", fullname="Wendy Williams", nickname="windy"),
        User(name="mary", fullname="Mary Contrary", nickname="mary"),
        User(name="fred", fullname="Fred Flintstone", nickname="freddy"),
    ]
)

ed_user.nickname = "eddie"

print(session.dirty)

print(session.new)

session.commit()

print(ed_user.id)

ed_user.name = "Edwardo"

fake_user = User(name="fakeuser", fullname="Invalid", nickname="12345")
session.add(fake_user)

session.query(User).filter(User.name.in_(["Edwardo", "fakeuser"])).all()

session.rollback()

print(ed_user.name)

print(fake_user in session)

session.query(User).filter(User.name.in_(["ed", "fakeuser"])).all()

for instance in session.query(User).order_by(User.id):
    print(instance.name, instance.fullname)

for name, fullname in session.query(User.name, User.fullname):
    print(name, fullname)

for row in session.query(User.name.label("name_label")).all():
    print(row.name_label)

from sqlalchemy.orm import aliased
user_alias = aliased(User, name="user_alias")

for row in session.query(user_alias, user_alias.name).all():
    print(row.user_alias)

for u in session.query(User).order_by(User.id)[1:3]:
    print(u)

for (name,) in session.query(User.name).filter_by(fullname="Ed Jones"):
    print(name)

for (name,) in session.query(User.name).filter(User.fullname == "Ed Jones"):
    print(name)

for user in (
     session.query(User).filter(User.name == "ed").filter(User.fullname == "Ed Jones")
):
    print(user)

query = session.query(User)

query.filter(User.name == "ed")

query.filter(User.name != "ed")

query.filter(User.name.like('%ed%'))

query.filter(User.name.ilike('%ed%'))

query.filter(User.name.in_(["ed", "wendy", "jack"]))

# works with query objects too:
query.filter(User.name.in_(session.query(User.name).filter(User.name.like("%ed%"))))

# use tuple_() for composite (multi-column) queries
from sqlalchemy import tuple_

query.filter(
    tuple_(User.name, User.nickname).in_([("ed", "edsnickname"), ("wendy", "windy")])
)

query.filter(~User.name.in_(["ed", "wendy", "jack"]))

query.filter(User.name == None)

# alternatively, if pep8/linters are a concern
query.filter(User.name.is_(None))

query.filter(User.name != None)

# alternatively, if pep8/linters are a concern
query.filter(User.name.is_not(None))

# use and_()
from sqlalchemy import and_
query.filter(and_(User.name == 'ed', User.fullname == 'Ed Jones'))

# or send multiple expressions to .filter()
query.filter(User.name == 'ed', User.fullname == 'Ed Jones')

# or chain multiple filter()/filter_by() calls
query.filter(User.name == 'ed').filter(User.fullname == 'Ed Jones')

from sqlalchemy import or_
query.filter(or_(User.name == 'ed', User.name == 'wendy'))

query.filter(User.name.match('wendy'))

query = session.query(User).filter(User.name.like("%ed")).order_by(User.id)
print("Printing ALL")
print(query.all())

print(query.first())

for user in session.query(User).filter(text("id<224")).order_by(text("id")).all():
    print(user.name)

stmt = text("SELECT name, id FROM users where name=:name")
stmt = stmt.columns(User.name, User.id)
print(session.query(User.id, User.name).from_statement(stmt).params(name="ed").all())

print(session.query(func.count(User.name), User.name).group_by(User.name).all())

#---- Building Relationship --------