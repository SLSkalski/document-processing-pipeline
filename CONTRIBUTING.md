# Contributing to Document Processing Pipeline

We welcome contributions to this project! Here's how you can help improve the document processing pipeline.

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- Git
- Virtual environment (recommended)

### Setup Development Environment

1. **Fork the repository** on GitHub
2. **Clone your fork**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/document-processing-pipeline.git
   cd document-processing-pipeline
   ```

3. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -e ".[dev]"
   ```

5. **Run tests** to ensure everything works:
   ```bash
   python minimal_test.py
   pytest tests/
   ```

## 🎯 How to Contribute

### Reporting Issues
- Use GitHub Issues to report bugs
- Include detailed information:
  - OS and Python version
  - Steps to reproduce
  - Expected vs actual behavior
  - Relevant configuration

### Suggesting Features
- Use GitHub Discussions for feature requests
- Explain the use case and benefits
- Consider implementation complexity

### Code Contributions

#### Before You Start
1. **Check existing issues** to avoid duplicate work
2. **Create an issue** for major changes to discuss approach
3. **Create a branch** for your feature/fix:
   ```bash
   git checkout -b feature/your-feature-name
   ```

#### Code Standards
- **Python Style**: Follow PEP 8
- **Type Hints**: Use type annotations where possible
- **Docstrings**: Use Google-style docstrings
- **Tests**: Include tests for new functionality

#### Development Workflow

1. **Make your changes**
2. **Run code formatting**:
   ```bash
   black src/ tests/
   isort src/ tests/
   ```

3. **Run type checking**:
   ```bash
   mypy src/
   ```

4. **Run tests**:
   ```bash
   pytest tests/ -v
   ```

5. **Commit your changes**:
   ```bash
   git add .
   git commit -m "feat: add new feature description"
   ```

6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request** on GitHub

#### Commit Message Format
Use conventional commits:
- `feat:` new features
- `fix:` bug fixes
- `docs:` documentation changes
- `style:` formatting changes
- `refactor:` code restructuring
- `test:` adding tests
- `chore:` maintenance tasks

## 🧪 Testing

### Running Tests
```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_processors.py

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

### Writing Tests
- Place tests in `tests/` directory
- Use descriptive test names
- Test both success and error cases
- Include integration tests for key workflows

## 📚 Documentation

### Code Documentation
- Use clear, descriptive variable names
- Add docstrings to classes and functions
- Include type hints
- Comment complex logic

### User Documentation
- Update README.md for user-facing changes
- Add examples for new features
- Update configuration documentation

## 🎨 Areas for Contribution

### High Priority
- Additional document format support (DOCX, TXT, etc.)
- Performance optimizations
- Error handling improvements
- Better progress reporting

### Medium Priority
- Web interface development
- Additional output formats
- Configuration UI
- Batch processing enhancements

### Low Priority
- Additional visualization options
- Custom AI model integration
- Cloud deployment tools
- Advanced analytics

## 🤝 Community Guidelines

### Code of Conduct
- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Focus on what's best for the community

### Getting Help
- **GitHub Discussions**: General questions and ideas
- **GitHub Issues**: Bug reports and feature requests
- **Code Reviews**: Learn from feedback on PRs

## 🎉 Recognition

Contributors will be:
- Added to the contributors list
- Mentioned in release notes for significant contributions
- Acknowledged in documentation

## 📝 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 📞 Contact

For questions about contributing:
- Open a GitHub Discussion
- Create an issue with the "question" label

Thank you for contributing to make document processing better for everyone! 🚀