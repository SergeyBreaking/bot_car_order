from bot_config import bot
from database import session_scope, Del_model


async def add_message_to_del(message):
    with session_scope() as session:
        try:
            # print(message)
            chat_id = message.chat.id
            message_id = message.message_id
            print("Create ", chat_id, message_id)
            records = await Del_model.create_record(session, chat_id, message_id)
            return records
        except Exception as e:
            print(f"Add message Eror: {e}")


async def delete_messages(chat_id: int):
    with session_scope() as session:
        records = await Del_model.get_all_records(session, chat_id)
        for record in records:
            try:
                print("Delete ", record.chat_id, record.message_id)
                await bot.delete_message(chat_id=record.chat_id, message_id=record.message_id)
            except Exception as e:
                print(f"Delete message Eror: {e}")
            finally:
                records = await Del_model.del_record(session, record.id)