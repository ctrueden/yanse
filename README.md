# yet another napari script editor (yanse / 艳色)

An embedded script editor for napari that allows you to write, edit, and execute Python scripts directly within the napari interface.

## Features

- **Embedded Editor**: Write and edit Python scripts in a dedicated editor pane
- **Syntax Highlighting**: Basic syntax highlighting for Python code
- **File Operations**: Load and save Python files
- **Script Execution**: Run scripts directly within the napari environment
- **napari Integration**: Access the napari viewer instance from your scripts

## Installation

Install yanse via [pip]:

```bash
pip install git+https://github.com/ctrueden/yanse.git
```

No release yet -- this project was quickly vibe coded. ;-) But ostensibly working.

## Usage

1. Launch napari
2. Open the script editor from the Plugins menu: `Plugins > yanse: Script Editor`
3. Write your Python script in the editor
4. Click "Run Script" to execute the code
5. Use "Load File" and "Save File" to work with Python files

### Accessing napari

In your scripts, you can access the napari viewer instance:

```python
# The 'viewer' variable gives you access to the napari viewer
import numpy as np

# Add a random image
data = np.random.random((100, 100))
viewer.add_image(data, name='Random Image')

# Access existing layers
print(f"Current layers: {[layer.name for layer in viewer.layers]}")
```

## Requirements

- napari
- qtpy
- magicgui
- pygments (for syntax highlighting)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

To maximize the flexibility of downstream projects to use and adapt
this code, this plugin is [Unlicensed](https://unlicense.org/).
See the [UNLICENSE](UNLICENSE) file for details.

[pip]: https://pypi.org/project/pip/
[BSD-3]: http://opensource.org/licenses/BSD-3-Clause

## Alternatives

* [napari-script-editor](https://github.com/haesleinhuepf/napari-script-editor) by @haesleinhuepf
