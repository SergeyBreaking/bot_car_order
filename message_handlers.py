import requests
from aiogram import types, executor
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from bot_config import bot, dp
from database import session_scope, User, Messages, Car_marka, Car_model, K_auto, Tg_channel, K_auto_corea, All_marki, \
    create_car_image_table, create_car_table, engine, create_all_tables, States_user
from del_from_db import add_message_to_del, delete_messages
from sqlalchemy import cast, Integer, desc, func, inspect
import datetime
from typing import List
from operator import attrgetter
import io
from paginator import Paginator
from kpp_changer import format_kpp

# create_all_tables()
global_list = {}
global_list_images = {}
with session_scope() as session:
    all_tables = session.query(All_marki).filter(All_marki.car_model != None,
                                                 All_marki.car_model_image != None).distinct().order_by(
        All_marki.car_model).all()

    for table_name in all_tables:
        # table_model = {
        #     # "table_name": table_name[0]
        #     table_name[0]: create_car_table(table_name[0])
        # }

        key = f'{table_name.car_model}'
        value = create_car_table(table_name.car_model)
        global_list[key] = value

        # key_image = f'{table_name.car_model_image}'
        value_image = create_car_image_table(table_name.car_model_image)
        global_list_images[key] = value_image
        # print(value)
        # all_tables_images = session.query(value).filter(value.id == )

print(global_list)
print(global_list_images)


# with session_scope() as session:
#     test = session.query(global_list['audi']).first()
#
#     print(test)

# sorted_models = session.query(eval(table).car_model).filter(
#     eval(table).car_model.isnot(None)
# ).distinct().order_by(eval(table).car_model).all()

class States(StatesGroup):
    table_name = State()
    user_start = State()
    user_jap_cars = State()
    user_kor_cars = State()
    user_jap_cars_model = State()
    user_kor_cars_model = State()
    user_car_model = State()
    user_car_marka = State()
    user_car_year = State()
    table_mod_state = State()
    cars_images = State()


@dp.message_handler(commands=['buy'])
async def buy_cmd(message: types.Message):
    if message.text == '/buy':
        await message.answer('Хочешь такого же бота? Пиши @it_revolver')


@dp.message_handler(commands=['start'])
async def start_cmd(message: types.Message, state: FSMContext):
    if message.text == '/start':
        await state.finish()
        with session_scope() as session:
            # user = session.query(User).filter_by(tg_id=message.from_user.id).first()

            markup = InlineKeyboardMarkup()
            markup.row(
                # InlineKeyboardButton("🇰🇷Авто из Кореи🇰🇷", callback_data="cars_korean"),
                # InlineKeyboardButton("🇯🇵Авто из Японии🇯🇵", callback_data="cars_japan"),
                InlineKeyboardButton('🇨🇳Авто из Китая🇨🇳', callback_data='cars_china')
            )
            await message.answer(
                "Приветствуем в нашем Telegram боте, посвященном автомобилям с китайских аукционов! 🚗✨ Здесь найдете актуальные предложения и возможность приобрести автомобиль своей мечты.\n\nНаш бот предлагает удобный доступ к информации о доступных автомобилях с китайских аукционах. Вы сможете просмотреть характеристики каждого авто, включая фото и технические данные.\n\nДля начала работы просто отправьте нам сообщение или воспользуйтесь командами в меню. Мы с удовольствием поможем вам найти и купить автомобиль вашей мечты. Удачных покупок! 🤩🚀",
                reply_markup=markup)


@dp.callback_query_handler(lambda c: c.data.startswith('start'))
async def get_start(callback_query: types.CallbackQuery, state: FSMContext):
    await state.finish()
    st = callback_query.data
    if st == "start":
        await callback_query.message.delete()
        markup = InlineKeyboardMarkup()
        markup.row(
            # InlineKeyboardButton("🇰🇷Авто из Кореи🇰🇷", callback_data="cars_korean"),
            # InlineKeyboardButton("🇯🇵Авто из Японии🇯🇵", callback_data="cars_japan"),
            InlineKeyboardButton('🇨🇳Авто из Китая🇨🇳', callback_data='cars_china')
        )
        await callback_query.message.answer(
            "Приветствуем в нашем Telegram боте, посвященном автомобилям с китайских аукционов! 🚗✨ Здесь найдете актуальные предложения и возможность приобрести автомобиль своей мечты.\n\nНаш бот предлагает удобный доступ к информации о доступных автомобилях c китайских аукционах. Вы сможете просмотреть характеристики каждого авто, включая фото и технические данные.\n\nДля начала работы просто отправьте нам сообщение или воспользуйтесь командами в меню. Мы с удовольствием поможем вам найти и купить автомобиль вашей мечты. Удачных покупок! 🤩🚀",
            reply_markup=markup)


@dp.callback_query_handler(lambda c: c.data.startswith('cars_'))
async def buts(callback_query: types.CallbackQuery, state: FSMContext):
    button = callback_query.data.split('_')[-1]
    with session_scope() as session:
        if button == "china":
            user = callback_query.from_user
            username = user.username
            tg_id = user.id
            # print(user, username, tg_id, button)

            state_us = session.query(States_user).filter(States_user.username == username,
                                                         States_user.tg_id == tg_id).first()
            if state_us:
                pass
            else:
                new_state = States_user(username=username, tg_id=tg_id)
                session.add(new_state)

            session.commit()
            table = 'All_marki'
            table_name = await state.update_data(table_name=table)
            await callback_query.message.delete()
            markup = InlineKeyboardMarkup(row_width=3)
            sorted_models = session.query(eval(table).car_model).filter(
                eval(table).car_model.isnot(None)
            ).distinct().order_by(eval(table).car_model).all()

            buttons_marka = []

            for model in sorted_models:
                if model and inspect(engine).has_table(global_list[model.car_model].__tablename__):
                    # if model:
                    buttons_marka.append(
                        types.InlineKeyboardButton(text=f'{model.car_model.upper()}',
                                                   callback_data=f'car_model_{model.car_model}')
                    )

                else:
                    pass
            markup.add(*buttons_marka)
            # markup.add(types.InlineKeyboardButton('Назад', callback_data='start'))
            paginator = Paginator(data=markup, size=10, dp=dp, marka=button, city='china')
            await callback_query.message.answer("ВЫБЕРИТЕ МАРКУ АВТОМОБИЛЯ🚘", reply_markup=paginator())

        # if button == 'korean':
        #     table = 'K_auto_corea'
        #     table_name = await state.update_data(table_name=table)
        #     await callback_query.message.delete()
        #     markup = InlineKeyboardMarkup(row_width=3)
        #     sorted_models = session.query(eval(table).marka_name).filter(
        #         eval(table).marka_name.isnot(None),
        #         # K_auto_corea.avg_price.isnot(None),
        #         # K_auto_corea.avg_price != 0,
        #         eval(table).year.isnot(None),
        #         eval(table).year != 0,
        #         eval(table).eng_v.isnot(None),
        #         eval(table).eng_v != 0,
        #         eval(table).mileage.isnot(None),
        #         eval(table).color.isnot(None),
        #         # K_auto_corea.kpp.isnot(None),
        #         eval(table).lot.isnot(None),
        #         # K_auto_corea.pw.isnot(None)
        #         # K_auto_corea.pw != '0'
        #         eval(table).images.isnot(None)
        #     ).distinct().order_by(eval(table).marka_name).all()
        #     buttons_marka = []
        #     for model in sorted_models:
        #         if model:
        #             buttons_marka.append(
        #                 types.InlineKeyboardButton(text=f'{model.marka_name}',
        #                                            callback_data=f'car_model_{model.marka_name}')
        #             )
        #
        #     markup.add(*buttons_marka)
        #     markup.add(types.InlineKeyboardButton('Назад', callback_data='start'))
        #     await callback_query.message.answer("ВЫБЕРИТЕ МАРКУ АВТОМОБИЛЯ🚘", reply_markup=markup)


@dp.callback_query_handler(lambda c: c.data.startswith('car_model_'))  # TOYOTA BMW AUDI...
async def cars_models(callback_query: types.CallbackQuery, state: FSMContext):
    button = callback_query.data[len('car_model_'):]
    with session_scope() as session:
        user = callback_query.from_user
        username = user.username
        tg_id = user.id
        print(user, username, tg_id, button)

        state_us = session.query(States_user).filter(States_user.username == username,
                                                     States_user.tg_id == tg_id).first()
        if state_us:
            state_us.marka = button
        else:
            new_state = States_user(username=username, tg_id=tg_id, marka=button)
            session.add(new_state)

        session.commit()

        sorted_marki = []
        car_m = state_us.marka
        # user_car_model = state_us.marka if state_us else None
        # await state.update_data(user_car_model=user_car_model)
        await callback_query.message.delete()
        table_data = await state.get_data()
        table = global_list[car_m]
        # table_models = create_car_table(button)
        # table_models_data = await state.update_data(table_mod_state=table_models)
        # car_mod = session.query(table_models).distinct(table_models.model).all()
        # print(car_mod)

        if table == 'K_auto':
            marka_id = session.query(Car_marka).filter_by(name=button).first()
            all_marki = session.query(Car_model).filter(Car_model.parent_id == marka_id.id).all()
            models_with_year = [model for model in all_marki if
                                session.query(K_auto).filter(K_auto.model_name == model.name, K_auto.avg_price != 0,
                                                             K_auto.year.isnot(None), K_auto.eng_v.isnot(None),
                                                             K_auto.mileage.isnot(None), K_auto.color.isnot(None),
                                                             K_auto.kpp.isnot(None), K_auto.lot.isnot(None)).first()]
            sorted_marki = sorted(models_with_year, key=attrgetter('name'))
            buttons_all_model = []
            buttons_model = []
            markup_models = InlineKeyboardMarkup(row_width=3)
            for marka in sorted_marki:
                buttons_all_model.append(
                    types.InlineKeyboardButton(text=f'{marka.name}', callback_data=f'car_marka_{marka.name}'))
            if buttons_all_model:
                markup_models.add(*buttons_all_model)
                paginator = Paginator(data=markup_models, size=10, dp=dp, marka=button, city='japan')
                await callback_query.message.answer(f"ВЫБЕРИТЕ МОДЕЛЬ {button.upper()} 🚘", reply_markup=paginator())
            else:
                await callback_query.message.answer('Моделей нет')
        else:
            # marka_id = session.query(K_auto_corea).filter(K_auto_corea.marka_name == button).distinct().all()
            # marka_id = session.query(eval(table)).filter(eval(table).car_model == button).distinct(
            #     eval(table).car_model).all()
            models_with_year = session.query(table).distinct(table.model).all()
            # models_with_year = [model for model in marka_id if
            #                     session.query(eval(table)).filter(
            #                         eval(table).marka_name == button,
            #                         eval(table).model_name.isnot(None),
            #                         # K_auto_corea.avg_price != 0,
            #                         eval(table).year.isnot(None),
            #                         eval(table).eng_v.isnot(None),
            #                         eval(table).mileage.isnot(None),
            #                         eval(table).color.isnot(None),
            #                         # K_auto_corea.kpp.isnot(None),
            #                         eval(table).lot.isnot(None)).distinct().first()]
            sorted_marki = sorted(set(models_with_year), key=attrgetter('model'))
            buttons_all_model = []
            buttons_model = []
            markup_models = InlineKeyboardMarkup(row_width=3)
            for marka in sorted_marki:
                buttons_all_model.append(
                    types.InlineKeyboardButton(text=f'{marka.model}',
                                               callback_data=f'car_marka_{marka.model}'))
            if buttons_all_model:
                markup_models.add(*buttons_all_model)
                paginator = Paginator(data=markup_models, size=10, dp=dp, marka=button, city='japan')
                await callback_query.message.answer(f"ВЫБЕРИТЕ МОДЕЛЬ {button.upper()} 🚘", reply_markup=paginator())
            else:
                await callback_query.message.answer('Моделей нет')


@dp.callback_query_handler(lambda c: c.data.startswith('car_marka_'))  # RAV4 3-SERIES A5
async def cars_years(callback_query: types.CallbackQuery, state: FSMContext):
    button = callback_query.data.split('_')[-1]
    await state.update_data(page=None)
    # print(button)
    with session_scope() as session:
        user = callback_query.from_user
        username = user.username
        tg_id = user.id
        state_us = session.query(States_user).filter(States_user.username == username,
                                                     States_user.tg_id == tg_id).first()
        user_car_model = state_us.marka
        car_data = await state.get_data()
        car_m = user_car_model
        print(car_m, 'CAR_M print')
        car_m_table = global_list[car_m]

    with session_scope() as session:
        user = callback_query.from_user
        username = user.username
        tg_id = user.id

        state_us = session.query(States_user).filter(States_user.username == username,
                                                     States_user.tg_id == tg_id).first()
        if state_us:
            state_us.model = button
            state_us.page = 0
        else:
            new_state = States_user(username=username, tg_id=tg_id, model=button, page=0)
            session.add(new_state)

        session.commit()
        user_car_marka = state_us.model if state_us else None
        # await callback_query.message.delete()
        await state.update_data(user_car_marka=user_car_marka)
        # print(car_model_from_state, 'carmodelfromstate')
        # with session_scope() as session:
        await callback_query.message.delete()
        # await state.update_data(user_car_marka=button)

        years = session.query(car_m_table.year).filter(
            car_m_table.model == button
        ).group_by(car_m_table.year, car_m_table.id).order_by(desc(car_m_table.year)).all()

        unique_years = set(year[0] for year in years)  # Получаем уникальные года

        mas_years = []
        for year in sorted(unique_years):
            mas_years.append(InlineKeyboardButton(f'{year}', callback_data=f'car_year_{year}'))

        markup_years = types.InlineKeyboardMarkup(row_width=3)
        markup_years.add(*mas_years)
        markup_years.add(types.InlineKeyboardButton('Назад', callback_data=f'car_model_{car_m}'))
        await delete_messages(callback_query.message.chat.id)
        await callback_query.message.answer(f"ВЫБЕРИТЕ ГОД ДЛЯ {button} 🚘", reply_markup=markup_years)


async def universal_text(session, callback_query, marka, model, year, page=0, state=None, car_m=None):
    car_data = await state.get_data()
    with session_scope() as session:
        user = callback_query.from_user
        username = user.username
        tg_id = user.id

        state_us = session.query(States_user).filter(States_user.username == username,
                                                     States_user.tg_id == tg_id).first()
        print('state_us.marka', state_us.marka, type(state_us.marka))
        car_m = state_us.marka
        page = state_us.page
        year = state_us.year
        # model = state_us.model
        # print(car_m)

    car_m_table = global_list[car_m]
    car_m_table_images = global_list_images[car_m]
    print(car_m_table_images, 'in universal_text')

    cars_info = session.query(car_m_table).filter(
        car_m_table.model == model,
        # car_m == model,
        car_m_table.year == str(year),
        # car_m_table.mileage != 0
    ).all()
    if not cars_info:
        mar_k = types.InlineKeyboardMarkup()
        mar_k.row(
            InlineKeyboardButton("Вернуться", callback_data='start')
        )
        await callback_query.message.answer("Извините, машина не найден в базе данных", reply_markup=mar_k)

        return
    print(marka, type(marka))
    print(model, type(model))
    print(year, type(year))
    print("page", page)
    print('cars_info_after', cars_info)
    print("cars info", cars_info)

    text = format_info(cars_info[page], car_m)
    # cars_images = session.query(car_m_table_images).filter(car_m_table_images.car_id == car_m_table.id).all()
    # text_images = format_info(cars_images[page])
    # print(text_images)
    # print(cars_images.xpath)

    return text, cars_info


@dp.callback_query_handler(lambda c: c.data.startswith('car_year_'))
async def cars_all_info(callback_query: types.CallbackQuery, state: FSMContext):
    button = int(callback_query.data.split('_')[-1])

    with session_scope() as session:
        user = callback_query.from_user
        username = user.username
        tg_id = user.id

        state_us = session.query(States_user).filter(States_user.username == username,
                                                     States_user.tg_id == tg_id).first()
        car_m = state_us.marka
        car_model = state_us.model
        page = state_us.page if state_us.page else 0
        print(page)
        if state_us:
            state_us.year = button
        else:
            new_state = States_user(username=username, tg_id=tg_id, year=button)
            session.add(new_state)

        session.commit()
        year = state_us.year
        user_car_year = state_us.year if state_us else None
    table_data = await state.get_data()
    await state.update_data(page=page)

    table = table_data.get('table_name')
    await state.update_data(user_car_year=user_car_year)

    with session_scope() as session:
        await callback_query.message.delete()
        # p = await state.get_data()
        # if not p.get('user_car_marka'):
        #     st = 'start'
        #     if st == "start":
        #         # await callback_query.message.delete()
        #         markup = InlineKeyboardMarkup()
        #         markup.row(
        #             # InlineKeyboardButton("🇰🇷Авто из Кореи🇰🇷", callback_data="cars_korean"),
        #             # InlineKeyboardButton("🇯🇵Авто из Японии🇯🇵", callback_data="cars_japan"),
        #             InlineKeyboardButton('🇨🇳Авто из Китая🇨🇳', callback_data='cars_china')
        #         )
        #         await callback_query.message.answer(
        #             "Приветствуем в нашем Telegram боте, посвященном автомобилям с китайских аукционов! 🚗✨ Здесь найдете актуальные предложения и возможность приобрести автомобиль своей мечты.\n\nНаш бот предлагает удобный доступ к информации о доступных автомобилях с китайских аукционах. Вы сможете просмотреть характеристики каждого авто, включая фото и технические данные.\n\nДля начала работы просто отправьте нам сообщение или воспользуйтесь командами в меню. Мы с удовольствием поможем вам найти и купить автомобиль вашей мечты. Удачных покупок! 🤩🚀",
        #             reply_markup=markup)
        #     return
        print(car_m, year, car_model, page, 'cars_all_info')
        text, cars_info = await universal_text(session, page=page, callback_query=callback_query,
                                               marka=car_m,
                                               model=car_model, year=year, state=state, car_m=car_m)

        car_data = await state.get_data()
        # car_m = car_data.get('user_car_model')
        car_m_table = global_list[car_m]
        images_table = global_list_images[car_m]
        # model = p.get('user_car_marka')

        car_images = session.query(images_table).filter(images_table.car_id == cars_info[page].id).first()
        user = callback_query.from_user
        username = user.username
        tg_id = user.id
        # print(username, tg_id)
        state_us = session.query(States_user).filter(States_user.username == username,
                                                     States_user.tg_id == tg_id).first()
        # images = await state.update_data(cars_images=car_images.car_id)
        if state_us:
            state_us.car_id_for_image = car_images.car_id
        else:
            new_state = States_user(username=username, tg_id=tg_id, car_id_for_image=car_images.car_id)
            session.add(new_state)

        session.commit()
        if car_images:
            image_url = car_images.image_url
            response = requests.get(image_url)
            if response.status_code == 200:
                photo_bytes = response.content
                photo = types.InputFile(io.BytesIO(photo_bytes), filename='car_photo.jpg')
                await callback_query.message.answer_photo(photo, caption=text,
                                                          reply_markup=construct_keyboard_view(cars_info, page,
                                                                                               marka=car_m,
                                                                                               model=car_model,
                                                                                               url=cars_info[
                                                                                                   page].xpath),
                                                          parse_mode=types.ParseMode.HTML)
            else:
                no_photo = 'https://ibb.co/6Z0MPm7'
                await callback_query.message.delete()
                await callback_query.message.answer_photo(no_photo, caption=text,
                                                          reply_markup=construct_keyboard_view(cars_info, page,
                                                                                               marka=car_m,
                                                                                               model=car_model,
                                                                                               url=cars_info[
                                                                                                   page].xpath),
                                                          parse_mode=types.ParseMode.HTML)
        else:
            await callback_query.message.answer(text, reply_markup=construct_keyboard_view(cars_info, page,
                                                                                           marka=car_m,
                                                                                           model=car_model,
                                                                                           url=cars_info[page].xpath))


@dp.callback_query_handler(text_startswith='my_page_')
async def page(call: types.CallbackQuery, state: FSMContext):
    await delete_messages(call.message.chat.id)
    with session_scope() as session:
        # p = await state.get_data()
        page = int(call.data.split('_')[-1])
        user = call.from_user
        username = user.username
        tg_id = user.id
        print(username, tg_id)
        state_us = session.query(States_user).filter(States_user.username == username,
                                                     States_user.tg_id == tg_id).first()
        car_m = state_us.marka
        car_model = state_us.model
        year = state_us.year
        if state_us:
            state_us.page = page
        else:
            new_state = States_user(username=username, tg_id=tg_id, page=page)
            session.add(new_state)

        session.commit()
        page = state_us.page
        table_data = await state.get_data()
        table = table_data.get('table_name')
        # year = p.get('user_car_year')
        # page = state_us.page
        # await state.update_data(page = page)
        text, cars_info = await universal_text(session, page=page, callback_query=call, marka=car_m,
                                               model=car_model, year=year, state=state,
                                               car_m=state_us.marka)

        car_data = await state.get_data()
        # car_m = car_data.get('user_car_model')
        car_m_table = global_list[car_m]
        images_table = global_list_images[car_m]
        # print(images_table, 'in cars_all_info')

        car_images = session.query(images_table).filter(images_table.car_id == cars_info[page].id).first()
        images = await state.update_data(cars_images=car_images.car_id)
        # images = session.query(States_user).filter(car_images.car_id)
        if state_us:
            state_us.car_id_for_image = car_images.car_id
        else:
            new_state = States_user(username=username, tg_id=tg_id, car_id_for_image=car_images.car_id)
            session.add(new_state)

        session.commit()
        if car_images:
            image_url = car_images.image_url
            response = requests.get(image_url)
            if response.status_code == 200:
                photo_bytes = response.content
                photo = types.input_media.InputMediaPhoto(io.BytesIO(photo_bytes), filename='car_photo.jpg')
                await call.message.edit_media(media=photo)
                await call.message.edit_caption(caption=text,
                                                reply_markup=construct_keyboard_view(cars_info, page,
                                                                                     marka=car_m,
                                                                                     model=car_model,
                                                                                     url=cars_info[page].xpath),
                                                parse_mode=types.ParseMode.HTML)
            else:
                no_photo = 'https://ibb.co/6Z0MPm7'
                await call.message.delete()
                await call.message.answer_photo(no_photo, caption=text,
                                                reply_markup=construct_keyboard_view(cars_info, page,
                                                                                     marka=car_m,
                                                                                     model=car_model,
                                                                                     url=cars_info[page].xpath),
                                                parse_mode=types.ParseMode.HTML)
        else:
            await bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                                        reply_markup=construct_keyboard_view(cars_info, page,
                                                                             marka=car_m,
                                                                             model=car_model,
                                                                             url=cars_info[page].xpath))

        # # if cars_info[page].images:
        # #     photo_url = cars_info[page].images
        # #     response = requests.get(photo_url)
        # #     if response.status_code == 200:
        # #         photo_bytes = response.content
        # #         photo = types.input_media.InputMediaPhoto(io.BytesIO(photo_bytes), filename='car_photo.jpg')
        # #         await call.message.edit_media(media=photo)
        # #         await call.message.edit_caption(caption=text,
        # #                                         reply_markup=construct_keyboard_view(cars_info, page,
        # #                                                                              marka=p.get("user_car_marka")),
        # #                                         parse_mode=types.ParseMode.HTML)
        # #
        # #     else:
        # #         no_photo = 'https://ibb.co/6Z0MPm7'
        # #         await call.message.delete()
        # #         await call.message.answer_photo(no_photo, caption=text,
        # #                                         reply_markup=construct_keyboard_view(cars_info, page,
        # #                                                                              marka=p.get(
        # #                                                                                  "user_car_marka")),
        # #                                         parse_mode=types.ParseMode.HTML)
        # # else:
        # #     await bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
        # #                                 reply_markup=construct_keyboard_view(cars_info, page,
        # #                                                                      marka=p.get("user_car_marka")),
        # #                                 parse_mode=types.ParseMode.HTML)

        # await bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
        #                             reply_markup=construct_keyboard_view(cars_info, page,
        #                                                                  marka=p.get("user_car_marka")),
        #                             parse_mode=types.ParseMode.HTML)


@dp.callback_query_handler(text_startswith='car_manager')
async def call_manager(call: types.CallbackQuery):
    await bot.answer_callback_query(call.id, 'Функционал недоступен', show_alert=True)


def construct_keyboard_view(data: list, page: int, marka: str, model: str, url: str):
    length = len(data)
    buttons = []

    if page > 0:
        buttons.append(types.InlineKeyboardButton(text='⬅️', callback_data=f'my_page_{page - 1}'))

    buttons.append(types.InlineKeyboardButton(text=f'{page + 1}/{length}', callback_data=f'none'))
    if page < length - 1:
        buttons.append(types.InlineKeyboardButton(text='➡️', callback_data=f'my_page_{page + 1}'))

    with session_scope() as session:

        telegram_username = session.query(Tg_channel).filter_by(id=1).first()
        if telegram_username:
            telegram_account_link = f"https://t.me/{telegram_username.channel}"
            kb = types.InlineKeyboardMarkup(row_width=1).row(*buttons)
            kb.add(types.InlineKeyboardButton('Галерея фото', callback_data=f'gallery'),
                   types.InlineKeyboardButton('Связаться с менеджером', url=telegram_account_link),
                   types.InlineKeyboardButton('Ссылка на авто', url=url),
                   types.InlineKeyboardButton('Назад', callback_data=f'car_marka_{model}'))
        else:
            kb = types.InlineKeyboardMarkup(row_width=1).row(*buttons)
            kb.add(types.InlineKeyboardButton('Галерея фото', callback_data=f'gallery'),
                   types.InlineKeyboardButton('Связаться с менеджером', callback_data='car_manager'),
                   types.InlineKeyboardButton('Ссылка на авто', url=url),
                   types.InlineKeyboardButton('Назад', callback_data=f'car_marka_{model}'))

    return kb


def construct_images(data: list, page: int, year: int, marka: str, url: str, car_m: str):
    length = len(data)
    buttons = []
    print(page, 'page in construct_images')
    if page > 0:
        buttons.append(types.InlineKeyboardButton(text='⬅️', callback_data=f'image_{page - 1}'))

    buttons.append(types.InlineKeyboardButton(text=f'{page + 1}/{length}', callback_data=f'none'))
    if page < length - 1:
        buttons.append(types.InlineKeyboardButton(text='➡️', callback_data=f'image_{page + 1}'))

    with session_scope() as session:
        kb_images = types.InlineKeyboardMarkup(row_width=1).row(*buttons)
        kb_images.add(types.InlineKeyboardButton('Вернуться к авто', callback_data=f'car_year_{year}'))

    return kb_images


@dp.callback_query_handler(text_startswith='gallery')
async def show_all_car_photos(callback_query: types.CallbackQuery, state: FSMContext):
    await callback_query.message.delete()
    p = await state.get_data()
    # page = int(callback_query.data.split('_')[-1])
    with session_scope() as session:
        user = callback_query.from_user
        username = user.username
        tg_id = user.id
        state_us = session.query(States_user).filter(States_user.username == username,
                                                     States_user.tg_id == tg_id).first()
        car_m = state_us.marka
        year = state_us.year
        car_id = state_us.car_id_for_image
        # page = state_us.page_image
    # year = p.get('user_car_year')
    # car_id = p.get('cars_images')
    # if car_id == None:
    #     car_id = 1
    car_data = await state.get_data()
    # car_m = car_data.get('user_car_model')
    car_m_table = global_list[car_m]
    images_table = global_list_images[car_m]
    with session_scope() as session:
        print(car_id, 'in gallery')
        all_cars_images = session.query(images_table).filter(images_table.car_id == car_id).all()
        media = []
        for i in range(len(all_cars_images)):
            media.append(types.InputMediaPhoto(media=all_cars_images[i].image_url))
        kb_images = construct_images(all_cars_images, page=0, marka=car_m, url=str(all_cars_images), year=year,
                                     car_m=car_m)
        await callback_query.message.answer_photo(photo=all_cars_images[0].image_url, reply_markup=kb_images)
        # await bot.send_message(chat_id=callback_query.message.chat.id, text="Галерея фото", reply_markup=kb_images)


@dp.callback_query_handler(text_startswith='image_')
async def page(call: types.CallbackQuery, state: FSMContext):
    with session_scope() as session:
        await delete_messages(call.message.chat.id)
        # p = await state.get_data()
        # table_data = await state.get_data()
        # car_id = p.get('cars_images')
        # if car_id == None:
        #     car_id = 1
        # table = table_data.get('table_name')
        # year = p.get('user_car_year')
        # page = int(call.data.split('_')[-1])
        # cars_info = await universal_text(session, page=page, callback_query=call, marka=p.get('user_car_marka'),
        #                                  model=p.get('user_car_model'), year=p.get('user_car_year'), state=state)
        # print(cars_info)
        page = int(call.data.split('_')[-1])
        print('imagessssss')
        with session_scope() as session:
            user = call.from_user
            username = user.username
            tg_id = user.id
            state_us = session.query(States_user).filter(States_user.username == username,
                                                         States_user.tg_id == tg_id).first()
            car_m = state_us.marka
            # page = state_us.page_image
            year = state_us.year
            car_id = state_us.car_id_for_image
            print(car_id, 'in image_')
            if state_us:
                state_us.page_image = page
            else:
                new_state = States_user(username=username, tg_id=tg_id, page_image=page)
                session.add(new_state)
        car_data = await state.get_data()
        # car_m = car_data.get('user_car_model')
        car_m_table = global_list[car_m]
        images_table = global_list_images[car_m]
        # print(images_table, 'in cars_all_info')

        all_cars_images = session.query(images_table).filter(images_table.car_id == car_id).all()
        # media = []
        # for i in range(len(all_cars_images)):
        #     media.append(types.InputMediaPhoto(media=all_cars_images[i].image_url))
        kb_images = construct_images(all_cars_images, page=page, marka=car_m, url=str(all_cars_images), year=year,
                                     car_m=car_m)
        image_url = all_cars_images[page].image_url
        response = requests.get(image_url)
        if response.status_code == 200:
            photo_bytes = response.content
            photo = types.input_media.InputMediaPhoto(io.BytesIO(photo_bytes), filename='car_photo.jpg')
        await bot.edit_message_media(media=photo, chat_id=call.message.chat.id, message_id=call.message.message_id,
                                     reply_markup=kb_images)


def format_info(car_info, car_m):
    mileage_formatted = '{:,}'.format(car_info.mileage).replace(",", " ")
    avg_price_formatted = '{:,}'.format(car_info.price).replace(",", " ")
    # kpp_formatted = format_kpp(car_info.kpp)

    no_info = 'Нет информации'
    if car_info.price:
        price_info = f"{avg_price_formatted} ¥"
    else:
        price_info = no_info
    # if car_info.eng_v:
    #     eng_v_info = f'{round(car_info.eng_v / 1000, 1)} л'
    # else:
    #     eng_v_info = no_info

    # text = f"<b>Марка:</b> {car_info.marka_name}\n" \
    #        f"<b>Модель:</b> {car_info.model_name}\n" \
    #        f"<b>Год выпуска:</b> {car_info.year}\n" \
    #        f"<b>Объем двигателя:</b> {car_info.eng_v}\n" \
    #        f'<b>Пробег:</b> {car_info.mileage} миль\n' \
    #        f"<b>Цвет:</b> {car_info.color if car_info.color else no_info}\n" \
    #        f"<b>КПП:</b> {kpp_formatted if car_info.kpp else no_info}\n" \
    #        f'<b>Цена:</b> {price_info}\n' \
    #        f'<b>Номер лота:</b> {car_info.lot if car_info.lot else no_info}'
    # car_data = await state.get_data()
    # car_m = car_data.get('user_car_model')
    # table_data = await state.get_data()
    # table = table_data.get('table_name')
    # marka_n = session.query(table).filter(table.car_model == car_m).first()
    mod = " ".join(car_info.model.split(' ')[1:])
    text = f"<b>Марка:</b> {car_m}\n" \
           f"<b>Модель:</b> {mod.strip()}\n" \
           f"<b>Кузов:</b> {format_field(car_info.kuzov)}\n" \
           f"<b>Привод:</b> {format_field(car_info.privod)}\n" \
           f"<b>Год выпуска:</b> {format_field(car_info.year)}\n" \
           f"<b>Объем двигателя:</b> {format_engine(car_info.eng_v)}\n" \
           f"<b>Тип двигателя:</b> {format_field(car_info.engine_type)}\n" \
           f"<b>Экологический класс:</b> {format_field(car_info.eco)}\n" \
           f'<b>Пробег:</b> {mileage_formatted} миль\n' \
           f"<b>Цвет:</b> {format_field(car_info.color)}\n" \
           f"<b>КПП:</b> {format_field(car_info.kpp)}\n" \
           f'<b>Цена:</b> {price_info}\n' \
           f'<b>Город лота:</b> {format_field(car_info.lot_city)}'

    return text


def format_field(value):
    if value == '-' or value is None or value == '':
        return 'Нет информации'
    return value

def format_engine(value):
    if value == '-':
        return 'Нет информации'
    elif 'T' in value or 'L' in value or 'pure electric' in value:
        return value
    else:
        return f"{value} л"
