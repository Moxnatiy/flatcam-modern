"""
Tcl shell commands.

Every module ``TclCommandXxx`` in this package defines a class ``TclCommandXxx``
(subclass of :class:`TclCommand`). All of them are discovered and registered
automatically.
"""

import importlib
import pkgutil

__all__ = []

_command_modules = {}

for _info in pkgutil.iter_modules(__path__):
    if _info.name.startswith('TclCommand') and _info.name != 'TclCommand':
        _command_modules[_info.name] = importlib.import_module(f'{__name__}.{_info.name}')
        __all__.append(_info.name)


def register_all_commands(app, commands):
    """
    Registers all known commands.

    :param app: FlatCAMApp
    :param commands: Dict of commands being updated
    :return: None
    """
    for class_name, mod in sorted(_command_modules.items()):
        class_type = getattr(mod, class_name)
        command_instance = class_type(app)

        for alias in command_instance.aliases:
            commands[alias] = {
                'fcn': command_instance.execute_wrapper,
                'help': command_instance.get_decorated_help()
            }
