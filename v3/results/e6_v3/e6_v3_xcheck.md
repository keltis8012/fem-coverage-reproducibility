# Independent cross-check with exp-arch analysis CSVs

| source | case | arch | gap mine | gap analyze | diff | alpha* mine | alpha* analyze | kappa mine | kappa analyze |
|---|---|---|---|---|---|---|---|---|---|
| E1_arch | psi | A1_MLP | 21.4060 | 21.4060 | 5.86e-06 | 0.0129052 | 0.0129052 | 8.1190 | 8.1190 |
| E1_arch | psi | A2_CNN | 22.1840 | 22.1840 | -3.80e-06 | 0.0133961 | 0.0133961 | 7.8143 | 7.8143 |
| E1_arch | psi | A3_UNet | 21.9060 | 21.9060 | -5.58e-06 | 0.0124986 | 0.0124986 | 8.4075 | 8.4075 |
| E1_arch | psi | A4_FNO | 20.8860 | 20.8860 | -2.23e-06 | 0.0140071 | 0.0140071 | 7.4772 | 7.4772 |
| E1_arch | psi | A5_DeepONet | 21.5640 | 21.5640 | 6.81e-06 | 0.01317 | 0.01317 | 7.9515 | 7.9515 |
| E1_arch | dispY | A1_MLP | -9.9920 | -9.9920 | 2.28e-06 | nan | nan | nan | nan |
| E1_arch | dispY | A2_CNN | -9.1380 | -9.1380 | -4.88e-07 | nan | nan | nan | nan |
| E1_arch | dispY | A3_UNet | -9.0940 | -9.0940 | 1.37e-07 | nan | nan | nan | nan |
| E1_arch | dispY | A4_FNO | -9.2420 | -9.2420 | -4.39e-06 | 0.266038 | 0.266039 | 0.3463 | 0.3463 |
| E1_arch | dispY | A5_DeepONet | -9.3640 | -9.3640 | 3.49e-06 | nan | nan | nan | nan |
| E1b_ext | confined_psi | A1_MLP | 20.4380 | 20.4380 | -2.18e-06 | 0.0132588 | 0.0132588 | 7.9048 | 7.9048 |
| E1b_ext | darcy_max | A1_MLP | -0.0700 | -0.0700 | 3.05e-07 | 0.0562148 | 0.0562148 | 1.8246 | 1.8246 |
| E1b_ext | equibiaxial_psi | A1_MLP | 22.7780 | 22.7780 | 3.69e-06 | 0.0119295 | 0.0119295 | 8.7905 | 8.7905 |
| E1b_ext | shear_psi | A1_MLP | 20.9100 | 20.9100 | -1.53e-07 | 0.0139214 | 0.0139214 | 7.5220 | 7.5220 |

max |gap diff| = 6.81e-06, max |kappa diff| = 1.37e-06
