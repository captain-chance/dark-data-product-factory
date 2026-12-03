-- Households and cars per statistical sector. 2025 uses Statbel's redrawn sectors: its codes do not
-- join to 2022, so compare the two years for the whole city only (Bram, video 2).
select 2022 as year, cd_sector as sector_code, total_huisH as households, total_wagens as cars
from read_csv_auto('data/auto_huishoudens_2022.csv')
union all
select 2025, cd_sector, ms_tot_hh, ms_tot_cars
from read_csv_auto('data/auto_huishoudens_2025.csv')
