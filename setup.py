from setuptools import setup, find_packages

setup(
    name="household_expiry_tracker_2026",
    version="2.5.0",  # Jumped to 2.5.0 to ensure a completely fresh version
    packages=find_packages(where="lib"),
    package_dir={"": "lib"},
    install_requires=[
        "boto3",
    ],
    author="Leena Kuberappa Shanthappa",
    description="An AWS-integrated household product expiry notification system",
    long_description="A cloud-based tracker that monitors household product expiry dates and sends notifications via AWS.",
    long_description_content_type="text/plain",
    url="https://github.com/Leena890/CPP_Expiry_tracker",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.6',
)