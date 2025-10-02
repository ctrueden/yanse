"""Dynamic discovery of SciJava script languages."""


def discover_scijava_languages(ij=None):
    """Discover available SciJava script languages.

    Args:
        ij: Optional ImageJ gateway instance. If None, will initialize.

    Returns:
        List of SciJavaLanguageSupport instances, one per available language.
        Returns empty list if SciJava is not available.
    """
    try:
        # Import here to gracefully handle missing optional dependency
        import imagej
        import scyjava

        from .language import SciJavaLanguageSupport
    except ImportError as e:
        # SciJava stack not installed
        print(f"DEBUG: Import failed: {e}")
        return []

    try:
        # Configure Java constraints for Java 11+
        print("DEBUG: Configuring Java constraints...")
        scyjava.config.set_java_constraints(version="11", fetch=True)

        # Get or create ImageJ instance
        print("DEBUG: Initializing ImageJ...")
        if ij is None:
            ij = imagej.init()
        print(f"DEBUG: ImageJ initialized: {ij}")

        # Install napari-imagej converters for automatic layer conversion
        try:
            from napari_imagej.types.converters import install_converters

            print("DEBUG: Installing napari-imagej converters...")
            install_converters()
            print("DEBUG: Converters installed successfully")
        except ImportError:
            print("DEBUG: napari-imagej not available, converters not installed")
        except Exception as e:  # noqa: BLE001
            print(f"DEBUG: Failed to install converters: {e}")

        # Get ScriptService from context
        print("DEBUG: Getting ScriptService...")
        script_service = ij.context().service(
            "org.scijava.script.ScriptService"
        )
        print(f"DEBUG: ScriptService: {script_service}")

        # Get all ScriptLanguage plugins
        print("DEBUG: Getting script languages...")
        script_languages = script_service.getLanguages()
        print(f"DEBUG: Found {len(list(script_languages))} language(s)")

        # Create LanguageSupport for each
        languages = []
        for script_lang in script_languages:
            try:
                print(f"DEBUG: Creating support for {script_lang.getLanguageName()}")
                lang_support = SciJavaLanguageSupport(script_lang, ij)
                languages.append(lang_support)
                print(f"DEBUG: Successfully added {lang_support.name}")
            except Exception as e:  # noqa: BLE001
                # Skip languages that fail to initialize
                print(f"DEBUG: Failed to create support for language: {e}")
                continue

        print(f"DEBUG: Returning {len(languages)} language(s)")
        return languages

    except Exception as e:  # noqa: BLE001
        # If discovery fails, return empty list
        print(f"DEBUG: Discovery failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return []


def get_scijava_language_by_name(name: str, ij=None):
    """Get a specific SciJava language by name.

    Args:
        name: Language name (e.g., "Groovy", "JavaScript")
        ij: Optional ImageJ gateway instance

    Returns:
        SciJavaLanguageSupport instance or None if not found
    """
    languages = discover_scijava_languages(ij)
    for lang in languages:
        if lang.name.lower() == name.lower():
            return lang
    return None
