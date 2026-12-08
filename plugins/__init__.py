"""
🦅 نظام Plugins - المكتشف الديناميكي
"""

import importlib
import logging
import os

logger = logging.getLogger(__name__)

def load_all_plugins(dp, bot, scheduler):
    """تحميل كل الـ plugins من المجلدات"""
    loaded = 0
    failed = 0
    
    plugins_dir = os.path.dirname(__file__)
    
    for folder in ['core', 'user', 'admin', 'features']:
        folder_path = os.path.join(plugins_dir, folder)
        if not os.path.exists(folder_path):
            continue
        
        for filename in os.listdir(folder_path):
            if filename.endswith('.py') and not filename.startswith('_'):
                plugin_name = filename[:-3]
                try:
                    module = importlib.import_module(f'plugins.{folder}.{plugin_name}')
                    if hasattr(module, 'setup'):
                        module.setup(dp, bot, scheduler)
                        loaded += 1
                        logger.info(f"✅ {folder}.{plugin_name}")
                except Exception as e:
                    failed += 1
                    logger.error(f"❌ {folder}.{plugin_name}: {e}")
    
    logger.info(f"📊 تم: {loaded} | فشل: {failed}")
