"""Daily prices of oil and what we make from it, from the U.S. Energy Information Administration (public domain).
https://www.eia.gov/dnav/pet/pet_pri_spt_s1_d.htm"""
import urllib.request
from pathlib import Path

FILES = {"wti": "RWTC", "brent": "RBRTE", "gasoline_new_york": "EER_EPMRU_PF4_Y35NY_DPG", "gasoline_gulf": "EER_EPMRU_PF4_RGC_DPG",
         "heating_oil": "EER_EPD2F_PF4_Y35NY_DPG", "jet_fuel": "EER_EPJK_PF4_RGC_DPG", "propane": "EER_EPLLPA_PF4_Y44MB_DPG"}

if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    for name, code in FILES.items():
        Path("data", name + ".xls").write_bytes(urllib.request.urlopen(f"https://www.eia.gov/dnav/pet/hist_xls/{code}d.xls").read())
        print("saved", name)
