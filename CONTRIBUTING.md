# Contributing Guide

Thank you for wanting to contribute to the Arabic Calligraphy Extractor project!

## How Can You Contribute?

### 1. Open an Issue

- Bug report
- Feature suggestion
- Documentation improvement
- Performance improvement

### 2. Submit a Pull Request

#### Steps:

1. **Fork the repository**
   ```bash
   # Click the Fork button on GitHub
   ```

2. **Clone it**
   ```bash
   git clone https://github.com/YOUR-USERNAME/arabic-calligraphy-extractor.git
   cd arabic-calligraphy-extractor
   ```

3. **Create a branch**
   ```bash
   git checkout -b feature/amazing-feature
   # or
   git checkout -b fix/bug-fix
   ```

4. **Make your changes**
   - Write code
   - Add tests
   - Update documentation

5. **Commit**
   ```bash
   git add .
   git commit -m "feat: Add amazing feature"
   ```

   **Commit message format:**
   - `feat:` New feature
   - `fix:` Bug fix
   - `docs:` Documentation
   - `style:` Formatting, punctuation, etc.
   - `refactor:` Code improvement
   - `test:` Adding tests
   - `chore:` Build, dependencies, etc.

6. **Push**
   ```bash
   git push origin feature/amazing-feature
   ```

7. **Open a Pull Request**
   - Open a PR on GitHub
   - Write a descriptive title and description
   - Link related issues

## Code Standards

### Python Code Style

- Follow **PEP 8** standards
- Use **type hints**
- Write **docstrings** (Google style)
- Maximum line length: 100 characters

### Example:

```python
def process_image(image_path: str, verbose: bool = False) -> Dict[str, Any]:
    """
    Processes an image and returns analysis results.

    Args:
        image_path: Path to the image file
        verbose: Detailed log output

    Returns:
        Analysis results dictionary

    Raises:
        FileNotFoundError: When image file is not found
    """
    pass
```

### Writing Tests

```python
import unittest

class TestImageProcessor(unittest.TestCase):
    def test_validate_image(self):
        """Image validation test."""
        processor = ImageProcessor()
        is_valid, error = processor.validate_image('test.jpg')
        self.assertTrue(is_valid)
```

## Tests

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Single test file
python -m pytest tests/test_basic.py

# With coverage
python -m pytest --cov=src tests/
```

### Adding New Tests

1. Create a `test_*.py` file in the `tests/` folder
2. Name test functions as `test_*`
3. Use assert for checks

## Documentation

- Include README.md updates
- Add usage examples for new features
- Write docstrings
- Update CHANGELOG.md

## Contribution Areas

### High Priority
- [ ] Performance improvements
- [ ] Bug fixes
- [ ] Test coverage increase
- [ ] Documentation improvements

### Medium Priority
- [ ] New features
- [ ] UI improvements
- [ ] Code refactoring
- [ ] Adding examples

### Low Priority
- [ ] Translation (i18n)
- [ ] Theme/style improvements

## Bug Reporting

When opening an issue, include:

1. **Descriptive title**
2. **Steps** (to reproduce)
3. **Expected behavior**
4. **Actual behavior**
5. **System information**
   - OS
   - Python version
   - Package versions
6. **Screenshot** (if available)
7. **Log output** (if available)

## Feature Suggestion

When opening an issue, include:

1. **Problem description**
2. **Proposed solution**
3. **Alternatives**
4. **Additional context**

## Checklist

Before submitting a PR:

- [ ] Code is PEP 8 compliant
- [ ] Tests are written and passing
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated
- [ ] Commit messages are meaningful
- [ ] Branch is up-to-date (merged from main)

## Code of Conduct

- Be respectful
- Give constructive criticism
- Be open to different opinions
- Think community-focused

## Contact

For questions:
- Open an issue
- Start a discussion
- Send an email

## Thank You

Every contribution is valuable! All contributions, big or small, advance the project.

Happy coding!
