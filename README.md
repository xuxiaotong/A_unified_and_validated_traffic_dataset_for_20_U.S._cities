# Table of Contents

- [Introduction](#introduction)
- [Dataset contents](#dataset-contents)
  - [Dataset structure](#dataset-structure)
  - [20 U.S. cities](#20-us-cities)
- [Dataset usage](#dataset-usage)
  - [Download](#download)
  - [Citation](#citation)
- [Reproducing the AequilibraE results](#reproducing-the-aequilibrae-results)
  - [Steps](#steps)
  - [Notes](#notes)
  - [Additional resources](#additional-resources)
- [Publication](#publication)
- [Contact](#contact)

# Introduction
This is an introduction to a unified and validated traffic dataset for 20 U.S. cities. The input data were all collected and processed from multi-source open public datasets. We applied two traffic modelling platforms ([TransCAD](https://www.caliper.com/tcovu.htm) and [AequilibraE](https://aequilibrae.com/latest/home.html)) simultaneously to obtain the final results.

<p align="center">
  <img src="figures/Visualization/visualization_by_TransCAD.png" width="100%" alt="TransCAD maps of traffic flows and volume-to-capacity ratios in 20 U.S. cities"><br>
  <strong>Traffic assignment results for 20 U.S. cities using TransCAD</strong>
</p>

<p align="center">
  <img src="figures/Visualization/visualization_by_AequilibraE.png" width="100%" alt="AequilibraE maps of traffic flows and volume-to-capacity ratios in 20 U.S. cities"><br>
  <strong>Traffic assignment results for 20 U.S. cities using AequilibraE</strong>
</p>

# Dataset contents

## Dataset structure

Each city has three folders. See [Figshare Version 5](https://doi.org/10.6084/m9.figshare.24235696.v5) for the full file list and descriptions.

- **01_Input_data** contains the [OpenStreetMap](https://www.openstreetmap.org/) road network, its visualization, and processed node, link, and origin–destination (OD) data. See the [input data notebook](Input%20data%20introduction.ipynb) for examples.
- **02_TransCAD_results** contains the TransCAD 9.0 network, assigned link flows, OD travel times, and a traffic flow map. See the [guide for TransCAD users](A%20guide%20for%20TransCAD%20users.md).
- **03_AequilibraE_results** contains the AequilibraE 0.9.3 network, link-level assignment results, and a traffic flow map.

## 20 U.S. cities
The 20 U.S. cities included in this dataset are listed below.

| No. |City           |State          |TAZs  |Nodes  |Links  |
|:----|:--------------|:--------------|:-----|:------|:------|
| 1   | San Francisco |  California   | 194  | 4986  | 18002 |
| 2   | Seattle       |  Washington   | 139  | 6891  | 27361 |
| 3   | Portland      |  Oregon       | 157  | 8245  | 31939 |
| 4   | Las Vegas     |  Nevada       | 175  | 7823  | 28831 |
| 5   | Chicago       |  Illinois     | 819  | 14434 | 54469 |
| 6   | New Orleans   |  Louisiana    | 185  | 7217  | 24073 |
| 7   | Austin        |  Texas        | 199  | 10717 | 40158 |
| 8   | Minneapolis   | Minnesota     | 130  | 4004  | 15363 |
| 9   | Dallas        | Texas         | 328  | 21389 | 77818 |
| 10  | Milwaukee         | Wisconsin | 234  | 8521  | 30747 |
| 11  | New York City     | New York  | 2005 | 28626 | 99410 |
| 12  | Washington    |  District of Columbia | 179  | 6136  | 23573 |
| 13  | Boston        |  Massachusetts        | 191  | 5542  | 20487 |
| 14  | Philadelphia  |  Pennsylvania         | 389  | 10410 | 38641 |
| 15  | Pittsburgh    |  Pennsylvania         | 149  | 3532  | 13662 |
| 16  | Miami         |  Florida              | 108  | 4121  | 15108 |
| 17  | Atlanta       | Georgia               | 141  | 5207  | 20243 |
| 18  | Phoenix       | Arizona               | 378  | 15324 | 58070 |
| 19  | Denver        |  Colorado             | 175  | 9205  | 34724 |
| 20  | Honolulu      |  Hawaii               | 117  | 2982  | 11205 |

The **Links** column counts directed records in each city's input link CSV, including centroid connectors.

# Dataset usage

## Download

[A unified and validated traffic dataset for 20 U.S. cities](https://doi.org/10.6084/m9.figshare.24235696)

## Citation

Xu, Xiaotong; Zheng, Zhenjie; Hu, Zijian; Feng, Kairui; Ma, Wei (2024). A unified and validated traffic dataset for 20 U.S. cities. figshare. Dataset. https://doi.org/10.6084/m9.figshare.24235696.v5

# Reproducing the AequilibraE results

## Steps

The San Francisco example was tested with Python 3.11, AequilibraE 0.9.3, NumPy 1.24.4, pandas 1.5.3, GeoPandas 0.14.4, and pyogrio 0.8.0.

1. Download and extract Version 5 of the dataset. Keep the folder name `A unified and validated traffic dataset for 20 US cities` unchanged.
2. Place [AequilibraE_assignment.py](AequilibraE_assignment.py) and [city_parameters.csv](city_parameters.csv) in the same parent directory as the extracted folder. The CSV specifies road capacities, speeds, connector settings, BPR parameters, the OD multiplier, and solver settings for each city.
3. Set `city_No` in the script to the two-digit city number from the table above. The default, `city_No = '01'`, selects San Francisco.
4. **Back up the original results if you plan to compare them.** Run `python AequilibraE_assignment.py` from the directory containing the script. This overwrites `network.csv` and `assignment_result.csv` in the selected city's `03_AequilibraE_results` folder.

## Notes

- The **OD matrix** uses traffic analysis zone (TAZ) centroid IDs for both rows and columns. The script selects `Node_ID` values where `Tract_Node = 1` in `cityname_node.csv` and applies the city's OD multiplier once to the trips in `cityname_od.csv`.
- **Link IDs** match the input `Link_ID` for road links and road-to-centroid connectors. For the centroid-to-road direction, the script adds 10,000,000 to the input ID.
- To match **assignment results** to network links within a city, join `assignment_result.csv` and `network.csv` on `link_id`. The script restores these IDs after using temporary IDs during assignment.

## Additional resources

For an illustrated walkthrough, see the [GitHub code](https://github.com/kelvinfkr/Unified_UE_US_cities/blob/main/Illustrative_unified_dataset_traffic_assignment.ipynb) or [Colab code](https://colab.research.google.com/drive/19iGXJAHx5_vvoZMbOmbBXdTwxzVogB2V?usp=sharing).

# Publication
Xu, X., Zheng, Z., Hu, Z. et al. A unified dataset for the city-scale traffic assignment model in 20 U.S. cities. Sci Data 11, 325 (2024). https://doi.org/10.1038/s41597-024-03149-8

# Contact
Xiaotong Xu: kid-a.xu@connect.polyu.hk
