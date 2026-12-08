"""
🦅 نظام Plugins - المكتشف التلقائي
يحمل كل الميزات تلقائياً من مجلد plugins/
"""

import os
import importlib
import logging

logger = logging.getLogger(__name__)

# قائمة الـ plugins المفعّلة
# لإضافة ميزة جديدة: فقط أضف اسم الملف هنا!
PLUGINS = [
    'user_menu',
    'admin_panel',
    'commercial',
]

def load_all_plugins(dp, bot, scheduler):
    """تحميل كل الـ plugins المفعّلة"""
    loaded = 0
    failed = 0
    
    for plugin_name in PLUGINS:
        try:
            # استيراد الـ plugin
            module = importlib.import_module(f'plugins.{plugin_name}')
            
            # استدعاء دالة setup إذا موجودة
            if hasattr(module, 'setup'):
                module.setup(dp, bot, scheduler)
                loaded += 1
                logger.info(f"✅ تم تحميل plugin: {plugin_name}")
            else:
                logger.warning(f"⚠️ plugin {plugin_name} لا يحتوي على دالة setup()")
                failed += 1
                
        except Exception as e:
            logger.error(f"❌ فشل تحميل plugin {plugin_name}: {e}")
            failed += 1
    
    logger.info(f"📊 تم تحميل {loaded} plugin، فشل {failed}")
