# Nemetschek IFC

A machine-learning project for analyzing and classifying **IFC (Industry Foundation Classes)** data from Building Information Modeling (BIM) models.

## Overview

**Nemetschek IFC** explores the use of machine learning to automatically identify and classify elements contained in IFC-based BIM models.

IFC is an open, vendor-neutral standard for exchanging BIM information between different software platforms. Automating the analysis of IFC files can help reduce manual processing and support applications such as BIM model understanding, semantic classification, information extraction, and model validation.

This repository contains the datasets, IFC files, source code, evaluation resources, model outputs, and final submission associated with the project.

## Project Goals

The main goals of this project are to:

* Analyze information contained in IFC/BIM models.
* Build a machine-learning pipeline for IFC element classification.
* Automatically classify BIM entities based on available IFC data.
* Evaluate model predictions using dedicated evaluation datasets.
* Investigate the potential of AI for automated BIM data processing.

## Repository Structure

```text
Nemetschek_ifc/
│
├── dataset/
│   └── Training and/or evaluation datasets
│
├── sample_hackathon_dataset_2/
│   └── Sample dataset provided for experimentation
│
├── extra_ifc_files/
│   └── Additional IFC/BIM model files
│
├── src/
│   └── Source code for data processing and model implementation
│
├── eval_temp/
│   └── Temporary evaluation files and results
│
├── model_output/
│   └── Generated model predictions and outputs
│
├── final_submission/
│   └── Final project/submission artifacts
│
├── confusion_matrix.png
│   └── Model classification performance visualization
│
└── requirements.txt
    └── Python dependencies
```

## How It Works

The project follows a general machine-learning workflow:

```text
IFC / BIM Models
       │
       ▼
Data Extraction & Preprocessing
       │
       ▼
Feature Preparation
       │
       ▼
Machine Learning Model
       │
       ▼
IFC Element Classification
       │
       ▼
Evaluation & Model Outputs
```

### 1. Data Preparation

IFC files and datasets are collected and processed to extract information that can be used by the machine-learning model.

### 2. Feature Processing

Relevant IFC/BIM attributes are transformed into features suitable for machine-learning algorithms.

### 3. Model Training

The prepared dataset is used to train a classification model capable of recognizing different BIM/IFC entities.

### 4. Prediction

The trained model generates predictions for previously unseen IFC data.

### 5. Evaluation

The predictions are evaluated against the expected labels. A confusion matrix is included in the repository to help visualize classification performance.

## Installation

Clone the repository:

```bash
git clone https://github.com/Perceptron04/Nemetschek_ifc.git
cd Nemetschek_ifc
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the environment.

**Linux/macOS:**

```bash
source .venv/bin/activate
```

**Windows:**

```bash
.venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

After installing the dependencies, the source code in the `src/` directory can be used to run the data-processing and machine-learning workflow.

A typical workflow is:

```bash
python <script_name>.py
```

The exact script and arguments depend on the implementation contained in the `src/` directory.

## Evaluation

Model performance can be analyzed using the evaluation resources provided in the repository.

The project includes a **confusion matrix** that provides a visual representation of classification results, making it possible to identify correctly classified categories as well as common classification errors.

## Dataset

The repository contains multiple IFC/BIM-related datasets, including:

* Training data
* Sample hackathon data
* Additional IFC model files
* Evaluation data

These datasets provide the input required for experimentation, model development, and evaluation.

## Technologies

The project primarily focuses on:

* **Python**
* **Machine Learning**
* **IFC (Industry Foundation Classes)**
* **BIM (Building Information Modeling)**
* **Data Processing**
* **Classification**
* **Model Evaluation**

The exact Python libraries and dependencies used by the project are listed in `requirements.txt`.

## Applications

An automated IFC classification system can potentially be useful for:

* BIM model analysis
* Automated BIM data processing
* IFC model validation
* Semantic enrichment of BIM models
* Information extraction
* Construction and architectural data analysis
* Interoperability workflows
* Large-scale BIM dataset processing

## Results

The repository contains generated model outputs and evaluation artifacts that can be used to assess the performance of the developed classification approach.

The `model_output/` and `final_submission/` directories contain the corresponding generated and submission-ready results.

## Future Improvements

Potential improvements to the project include:

* Improving classification accuracy.
* Supporting a wider range of IFC entity types.
* Adding more diverse IFC/BIM training data.
* Developing automated IFC feature extraction.
* Experimenting with advanced machine-learning and deep-learning models.
* Improving handling of imbalanced classes.
* Providing a complete command-line inference pipeline.
* Adding automated tests and reproducible evaluation scripts.

## Contributing

Contributions and improvements are welcome. If you would like to contribute:

1. Fork the repository.
2. Create a new branch.
3. Make your changes.
4. Test your implementation.
5. Submit a pull request.

## License

No license is currently specified in this repository. Please check with the project owner before using the code or datasets for redistribution or commercial purposes.

## Acknowledgements

This project was developed around the use of **IFC/BIM data and machine learning**, with repository materials associated with the Nemetschek IFC challenge/hackathon.

## Repository

**GitHub:** https://github.com/Perceptron04/Nemetschek_ifc
