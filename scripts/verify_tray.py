import gi
gi.require_version("Gio", "2.0")
from gi.repository import Gio, GLib

bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
items = bus.call_sync(
    "org.kde.StatusNotifierWatcher",
    "/StatusNotifierWatcher",
    "org.freedesktop.DBus.Properties",
    "Get",
    GLib.Variant("(ss)", ("org.kde.StatusNotifierWatcher", "RegisteredStatusNotifierItems")),
    None,
    Gio.DBusCallFlags.NONE,
    -1,
    None,
).unpack()[0]
print("Registered items:", items)
for item in items:
    service, path = item.split("/", 1)
    path = "/" + path
    try:
        props = bus.call_sync(
            service,
            path,
            "org.freedesktop.DBus.Properties",
            "GetAll",
            GLib.Variant("(s)", ("org.kde.StatusNotifierItem",)),
            None,
            Gio.DBusCallFlags.NONE,
            -1,
            None,
        ).unpack()[0]
        print(item, "->", props.get("Id"), "|", props.get("Title"), "|", props.get("IconName"), "| pixmap count:", len(props.get("IconPixmap", [])))
    except Exception as e:
        print(item, "error:", e)
