from telegram.ext import Application
from handlers.general import register_general_handlers
from handlers.admin import register_admin_handlers
from handlers.moderation import register_moderation_handlers
from handlers.welcome import register_welcome_handlers
from handlers.whisper import register_whisper_handlers
from handlers.utility import register_utility_handlers

def register_all_handlers(app: Application):
    register_general_handlers(app)
    register_admin_handlers(app)
    register_moderation_handlers(app)
    register_welcome_handlers(app)
    register_whisper_handlers(app)
    register_utility_handlers(app)
