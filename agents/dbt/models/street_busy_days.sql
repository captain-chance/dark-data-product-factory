-- How busy (druk) a street is: Telraam traffic per ordinary working day, 07:00 to 19:00 Leuven time.
-- Bram (video 1): give one number that matches the question and say what was counted.
-- Koen (video 6): a day counts only when all 12 hours of the window count.
with window_hours as (
    select t.*
    from {{ ref('telraam_hours') }} t
    join {{ ref('days') }} d on d.day = t.day_local
    where d.is_working_day and t.hour_of_day between 7 and 18
)
select
    segment_id,
    street,
    day_local as day,
    year(day_local) as year,
    sum(bike) as bikes,
    sum(car) as cars,
    sum(heavy) as heavy,
    sum(pedestrian) as pedestrians,
    sum(bike + car + heavy + pedestrian) as all_traffic
from window_hours
group by segment_id, street, day_local
having count(*) = 12
