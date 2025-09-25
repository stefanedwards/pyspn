from datetime import timedelta, time

def parse_time_is(x: str) -> str:
    time_is = x.lower()
    match time_is:
        case "s":
            time_is = "seconds"
        case "d":
            time_is = "days"
        case "m":
            time_is = "minutes"
        case "ms":
            time_is = "milliseconds"
        case "h":
            time_is = "hours"
        case "hr":
            time_is = "hours"
        case "w":
            time_is = "weeks"            
    if time_is not in ("days", "seconds", "microseconds", "milliseconds", "minutes", "hours", "weeks"):
        raise ValueError("Could not recognize `time_is` argument for converting numbers to time durations.")
    return time_is

def make_timedelta(x, time_is: str = "seconds") -> timedelta:
    if isinstance(x, timedelta):
        return x
    time_is = parse_time_is(time_is)
    args = { time_is: x }
    return timedelta(**args)



