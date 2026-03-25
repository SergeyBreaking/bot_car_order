from contextlib import contextmanager
import psycopg2
from sqlalchemy import create_engine, Column, Integer, String, Boolean, BigInteger, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

engine = create_engine('postgresql://china_car_auction:qxQfkRt3rqTzyJ76oHFy@80.89.239.246:5433/china_car_auction')
# engine = create_engine('postgresql://postgres:serge2002@127.0.0.1:5432/postgres')  # local
Session = sessionmaker(bind=engine)
Base = declarative_base()


def create_all_tables():
    Base.metadata.create_all(engine)


@contextmanager
def session_scope():
    session = Session()
    try:
        yield session
        session.commit()
    except:
        session.rollback()
        raise
    finally:
        session.close()


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    tg_id = Column(BigInteger)
    username = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    is_admin = Column(Boolean, default=False)


class Messages(Base):
    __tablename__ = 'messages'

    id = Column(Integer, primary_key=True)

    name = Column(String)
    text = Column(String)


class Del_model(Base):
    __tablename__ = 'to_delete'
    id = Column(Integer, primary_key=True)
    chat_id = Column(BigInteger)
    message_id = Column(Integer)
    user_tg_id = Column(BigInteger)

    @staticmethod
    async def create_record(session, chat_id, message_id):
        create_an_entry = Del_model(
            chat_id=chat_id,
            message_id=message_id
        )
        session.add(create_an_entry)
        session.commit()
        return create_an_entry

    @staticmethod
    async def get_all_records(session, chat_id):
        del_list = session.query(Del_model).filter(Del_model.chat_id == chat_id).all()
        return del_list

    @staticmethod
    async def del_record(session, id):
        record = session.query(Del_model).filter(Del_model.id == id).first()
        session.delete(record)
        return True


# class Cars_info(Base):
#     __tablename__ = 'cars_info'
#     id = Column(Integer, primary_key=True)
#     country = Column(String)
#     marka = Column(String)
#     model = Column(String)
#     year = Column(String)

class Car_marka(Base):
    __tablename__ = 'marka'
    id = Column(Integer, primary_key=True)
    name = Column(String)


class Car_model(Base):
    __tablename__ = 'model'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    parent_id = Column(Integer)


class K_corea_auto(Base):
    __tablename__ = 'k_corea_auto'
    id = Column(Integer, primary_key=True)
    marka_name = Column(String)
    model_name = Column(String)
    year = Column(Integer)
    marka_id = Column(String)


class K_auto(Base):
    __tablename__ = 'k_auto'
    id = Column(Integer, primary_key=True)
    code = Column(String)
    lot = Column(String)
    auction_type = Column(String)
    auction_date = Column(DateTime)
    auction = Column(String)
    marka_id = Column(String)
    model_id = Column(String)
    marka_name = Column(String)
    model_name = Column(String)
    year = Column(Integer)
    eng_v = Column(Integer)
    pw = Column(String)
    kuzov = Column(String)
    grade = Column(String)
    color = Column(String)
    kpp = Column(String)
    kpp_type = Column(String)
    priv = Column(String)
    mileage = Column(Integer)
    equip = Column(String)
    rate = Column(String)
    start = Column(String)
    finish = Column(String)
    status = Column(String)
    time = Column(DateTime)
    avg_price = Column(Integer)
    avg_string = Column(String)
    images = Column(String)


class Tg_channel(Base):
    __tablename__ = 'channel_change'
    id = Column(Integer, primary_key=True)
    channel = Column(String)


class K_auto_corea(Base):
    __tablename__ = 'k_corea_auto'
    __table_args__ = {'extend_existing': True}
    id = Column(Integer, primary_key=True)
    code = Column(String)
    lot = Column(String)
    auction_type = Column(String)
    auction_date = Column(DateTime)
    auction = Column(String)
    marka_id = Column(String)
    model_id = Column(String)
    marka_name = Column(String)
    model_name = Column(String)
    year = Column(Integer)
    eng_v = Column(Integer)
    pw = Column(String)
    kuzov = Column(String)
    grade = Column(String)
    color = Column(String)
    kpp = Column(String)
    kpp_type = Column(String)
    priv = Column(String)
    mileage = Column(Integer)
    equip = Column(String)
    rate = Column(String)
    start = Column(String)
    finish = Column(String)
    status = Column(String)
    time = Column(DateTime)
    avg_price = Column(Integer)
    avg_string = Column(String)
    images = Column(String)


class All_marki(Base):
    __tablename__ = 'all_marki'
    id = Column(Integer, primary_key=True)
    xpath_marka = Column(String)
    marka = Column(String)
    car_model = Column(String)
    car_model_image = Column(String)
    parse = Column(Boolean)


class States_user(Base):
    __tablename__ = 'states'
    id = Column(Integer, primary_key=True)
    username = Column(String)
    tg_id = Column(BigInteger)
    marka = Column(String)
    model = Column(String)
    year = Column(String)
    page = Column(Integer)
    page_image = Column(Integer)
    car_id_for_image = Column(Integer)


def create_car_table(table_name):
    attr_dict = {
        '__tablename__': table_name,
        'id': Column(Integer, primary_key=True),
        'model': Column(String),
        'xpath': Column(String),
        'year': Column(String),
        'color': Column(String),
        'kpp': Column(String),
        'mileage': Column(Integer),
        'kuzov': Column(String),
        'eco': Column(String),
        'eng_v': Column(String),
        'lot_date': Column(DateTime),
        'kpp_type': Column(String),
        'horse_power': Column(String),
        'engine_type': Column(String),
        'privod': Column(String),
        'lot_city': Column(String),
        'price': Column(Integer),
        'status': Column(Boolean)
    }
    Car_models_Class = type(f'Table{table_name}Class', (Base,), attr_dict)
    return Car_models_Class


def create_car_image_table(table_name):
    attr_dict__image = {
        '__tablename__': table_name,
        'id': Column(Integer, primary_key=True),
        'car_id': Column(Integer),
        'image_url': Column(String)
    }
    Car_immages_Class = type(f'TableImmage{table_name}Class', (Base,), attr_dict__image)
    return Car_immages_Class
