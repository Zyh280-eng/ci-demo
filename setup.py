from setuptools import find_packages, setup

setup(
    name="ci-demo",
    version="0.2.0",
    description="Python + requests + pytest + Allure API test framework demo",
    packages=find_packages(exclude=["tests*"]),
    python_requires=">=3.10",
    install_requires=["requests>=2.31"],
)
