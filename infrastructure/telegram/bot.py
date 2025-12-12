from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from typing import Dict, Any
import logging

from application.use_cases.update_user import UpdateUserUseCase
from application.use_cases.register_for_event import RegisterForEventUseCase
from application.use_cases.unregister_from_event import UnregisterFromEventUseCase
from application.use_cases.list_events import ListEventsUseCase
from application.dto import (
    UpdateUserCommand,
    RegisterEventCommand,
    UnregisterEventCommand,
    ListEventsQuery,
    Response, ResponseStatus, BusinessErrorCodes
)


class BotStates(StatesGroup):
    MAIN_MENU = State()
    WAITING_LAST_NAME = State()


def setup_bot_handlers(
    update_user_use_case: UpdateUserUseCase,
    register_event_use_case: RegisterForEventUseCase,
    unregister_event_use_case: UnregisterFromEventUseCase,
    list_events_use_case: ListEventsUseCase
):
    router = Router()

    # Main menu keyboard
    main_menu_keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Ввести фамилию")],
            [KeyboardButton(text="Выбрать мероприятие")],
            [KeyboardButton(text="Отписаться")]
        ],
        resize_keyboard=True
    )

    @router.message(F.text == "/start")
    async def cmd_start(message: Message, state: FSMContext):
        await state.set_state(BotStates.MAIN_MENU)
        await message.answer(
            "Добро пожаловать! Выберите действие:",
            reply_markup=main_menu_keyboard
        )

    @router.message(F.text == "Вернуться в меню", BotStates.WAITING_LAST_NAME)
    @router.message(F.text == "Вернуться в меню")
    async def cmd_return_to_menu(message: Message, state: FSMContext):
        await state.set_state(BotStates.MAIN_MENU)
        await message.answer(
            "Вы вернулись в главное меню. Выберите действие:",
            reply_markup=main_menu_keyboard
        )

    @router.message(F.text == "Ввести фамилию", BotStates.MAIN_MENU)
    async def cmd_enter_lastname(message: Message, state: FSMContext):
        await state.set_state(BotStates.WAITING_LAST_NAME)
        await message.answer(
            "Пожалуйста, введите вашу фамилию:",
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text="Вернуться в меню")]],
                resize_keyboard=True
            )
        )

    @router.message(BotStates.WAITING_LAST_NAME)
    async def process_lastname(message: Message, state: FSMContext):
        lastname = message.text.strip()
        
        if len(lastname) < 1:
            await message.answer("Фамилия не может быть пустой. Пожалуйста, введите вашу фамилию:")
            return
            
        command = UpdateUserCommand(
            type="update_user",
            user_id=message.from_user.id,
            last_name=lastname
        )
        
        response = await update_user_use_case.execute(command)
        
        if response.status == ResponseStatus.OK:
            await state.set_state(BotStates.MAIN_MENU)
            await message.answer(
                f"Ваша фамилия '{lastname}' сохранена!",
                reply_markup=main_menu_keyboard
            )
        else:
            await message.answer("Произошла ошибка при сохранении фамилии. Попробуйте снова.")

    @router.message(F.text == "Выбрать мероприятие", BotStates.MAIN_MENU)
    async def cmd_choose_event(message: Message):
        # Get list of events
        query = ListEventsQuery(type="list_events")
        response = await list_events_use_case.execute()
        
        if response.status != ResponseStatus.OK:
            await message.answer("Ошибка при получении списка мероприятий.")
            return
            
        # Create inline keyboard with events
        keyboard = InlineKeyboardMarkup(inline_keyboard=[])
        for event in response.events:
            keyboard.inline_keyboard.append([
                InlineKeyboardButton(
                    text=event["name"],
                    callback_data=f"register_{event['id']}"
                )
            ])
        
        # Add back button
        keyboard.inline_keyboard.append([
            InlineKeyboardButton(text="Назад в меню", callback_data="back_to_menu")
        ])
        
        await message.answer("Выберите мероприятие:", reply_markup=keyboard)

    @router.message(F.text == "Отписаться", BotStates.MAIN_MENU)
    async def cmd_unsubscribe(message: Message):
        # Get user's registered events
        user_id = message.from_user.id
        # We'll need to implement a method to get user's registered events
        # For now, we'll just list all events with unsubscribe option
        query = ListEventsQuery(type="list_events")
        response = await list_events_use_case.execute()
        
        if response.status != ResponseStatus.OK:
            await message.answer("Ошибка при получении списка мероприятий.")
            return
            
        # Create inline keyboard with events
        keyboard = InlineKeyboardMarkup(inline_keyboard=[])
        for event in response.events:
            keyboard.inline_keyboard.append([
                InlineKeyboardButton(
                    text=f"Отписаться от {event['name']}",
                    callback_data=f"unregister_{event['id']}"
                )
            ])
        
        # Add back button
        keyboard.inline_keyboard.append([
            InlineKeyboardButton(text="Назад в меню", callback_data="back_to_menu")
        ])
        
        await message.answer("Выберите мероприятие, от которого хотите отписаться:", reply_markup=keyboard)

    @router.callback_query(F.data.startswith("register_"))
    async def process_register_callback(callback: CallbackQuery):
        event_id = int(callback.data.split("_")[1])
        
        command = RegisterEventCommand(
            type="register_event",
            user_id=callback.from_user.id,
            event_id=event_id
        )
        
        response = await register_event_use_case.execute(command)
        
        if response.status == ResponseStatus.OK:
            await callback.answer(f"Вы успешно записались на мероприятие: {response.event_name}")
        elif response.code == BusinessErrorCodes.ALREADY_REGISTERED:
            await callback.answer(f"Вы уже записаны на это мероприятие: {response.event_name}", show_alert=True)
        else:
            await callback.answer("Произошла ошибка при регистрации", show_alert=True)
            
        # Edit the message to remove the inline keyboard
        await callback.message.edit_reply_markup(reply_markup=None)

    @router.callback_query(F.data.startswith("unregister_"))
    async def process_unregister_callback(callback: CallbackQuery):
        event_id = int(callback.data.split("_")[1])
        
        command = UnregisterEventCommand(
            type="unregister_event",
            user_id=callback.from_user.id,
            event_id=event_id
        )
        
        response = await unregister_event_use_case.execute(command)
        
        if response.status == ResponseStatus.OK:
            await callback.answer(f"Вы успешно отписались от мероприятия: {response.event_name}")
        elif response.code == BusinessErrorCodes.NOT_REGISTERED:
            await callback.answer(f"Вы не были записаны на это мероприятие: {response.event_name}", show_alert=True)
        else:
            await callback.answer("Произошла ошибка при отписке", show_alert=True)
            
        # Edit the message to remove the inline keyboard
        await callback.message.edit_reply_markup(reply_markup=None)

    @router.callback_query(F.data == "back_to_menu")
    async def process_back_to_menu_callback(callback: CallbackQuery, state: FSMContext):
        await state.set_state(BotStates.MAIN_MENU)
        await callback.message.edit_text(
            "Вы вернулись в главное меню. Выберите действие:",
            reply_markup=main_menu_keyboard
        )

    return router