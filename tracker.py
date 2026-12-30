import base64
import copy
import gzip
import hashlib
import hmac
import html as html_lib
import io
import json
import os
import random
import re
import threading
from datetime import datetime, timedelta, timezone
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

# --- VEREINSLOGO (direkt eingebettet, damit keine zusätzliche Bilddatei nötig ist) ---
FCA_LOGO_B64 = "iVBORw0KGgoAAAANSUhEUgAAAMAAAADACAMAAABlApw1AAAAwFBMVEX/2JnSpxz0v7T/7GD/39HptlXloeV/fwCqqgD/f//3vyf/0CD8xAAAAAAvJYMkHIvvuQhHOHRxWFnXphiuhzI4LH1YRGmHaUv+0QDFmSOVc0JiTGL//wA9MHobFpD8xQe8kin/vwB9YVGifTqceT3hrRH/qgBnUGD9xxH9xgz9xgr8xxTNnh7/fwD9yBr9yTH9ySf/////AAD/1DL/1E/7yFD9zCH+0ir603L//7kQDpe/vwD2vzv/ynL/5m///5lccCbEAAAAQHRSTlMH/wUHBQwEAgMCIEf+AP///v//////////////Af//0P8E/////wP/b5CvUv8CNBcrAgEVDg5ELAkE/wQRCQoFKpRv5AAAIO9JREFUeNrNPYdi2ziyuvYqRYIEWEBKFE1JlrvjJLt7u9f+/68eZgaVAik5cfYet8SRKXIG0wsGq/UHXZvbm1v66dcvnx7v7h8edrtdgpf64eHh/u7x05cV3XFzs9l81HtXH/GQzxsC/u3T/yrINdixa7e7v/v5yxvce3vz/P8EAbX08Mc/P90B6E2TLF7w+93D3ac/A943//X5343AZ4T+7Ze7BwVbcvXVABK/IDdt/p0IPAP0q5/vd+fAM8alFPqST5yxCEPd//IGdNj8mxC4vQWun0LP+HAYuyov0zTN9KV+LPOqK1rxxCaEuAc63G5+fwRQjXy6C6BnT/ui2qYa5LMLPy+rYi9ZgMPdV3jc598VgQ3wzs8PHvRMth3Anl681D3brvWQaJL7T2ZJfh8EAPx/3nnakokijwHvsdA5EoXg7gkPj2/fiML7Edj8bb3+6W5nF/8oTmUII4KsmF5xPV6nCkVigor6S3VwOOzu/qqe/TsgoCT3653lHbX2/tIDiHmlhFVO1A4oJdGOXZ5mwe1pJ8x9DaJw+4MR2DyvVw58XucOHIC9qwVnSwZA6ag2YLcsy2vuUHhb3z7/QASA+R8t80i1+A6O7ckXzGQZiz0gYb+bngbLSD8r2/b5RyGgyPvpwbxKdhYEtfTjwJJ3XUzWDocsq4QV50/v46PVezT/P+7Na4bKcIHigVG+E3p9Pfk45BaFuz+/x8FYvWP5fzbcIzsLflqIb4Ne06EoLQrVYEThPUS4FoGb9U9m+bnlfU8Avx2HQ25R6KT+8P6P65sPReB5s/6kl5+1DvzvWXzvEoYfs3RklghXmrWrEFCPujPMn2dnTPv9l+JJ/dSteerdlWy0uop9Xh/08hc/AnytFQwfEVc2Dz9dxUaXEdjcrn82tN5qUpctSz76Erl5uLBsdPMBCCj21+xjlz8tPh58X7oy8/zHKyKF1UX2/497Yh9uVqiSyQ+6uF6iLNevuAff5bsQ2Kx/0uy/N4q/TX7gZZhUv6V5+PMlD3V1QXw/abffrE3Fkx96GT7VbASifPvtCCj49WOrYGF+6CXINmcVYbB7XabBahH+F82bRFjLmj/24rRaWUlvu4DB6gr4hzRUDtc4zCp8qYuiq1RYpuKyuhUDv1511ZrepE/BKn8LAhZ+kb6HfZg8QGoiCCDp521VHK70W/Ursz399dOCHKwuwn8gOMrhKie/KtMQ8BCRdNvV1yChdXbWGi66fS8CGyO/rWb/i9pHhcdbY4nUH5DIKmq8iqLKt2lqPbb8Chdcq42sviQHqznvP4S/Yhehp9QERcZ7aTm+wXSvCuqH/VhpDFUAOl7SB6wLMPjrnHMaR+B5/XXnw19cIHhLwT0u7kRYOeUnGkQEBMTeeriwKIWHQfPwNuNVrOL+278I/v018OsAJ0srYO9mkmCv0jzvivog5HESDWfluMyXoycHzf2MZ7eKCzD5D+IK+Al8yI5IzP4zua/r1kLGcvXLvsdU14knzOJAOBf8sjolXdTcxTFYReG/Q/hlehF+DX56GhgAT/kS0DtG57IyTTFXjbdJT2g6+mg8XjYIg/ZNb65DYLN+JOAuws9qDQSsIxcaeNSbvQ541ENKlrCjVACXWeWnpaVGfim20J4R1+Zgcw0CRoEC8SFAuhCCZCUG9iwZ+yzF9HkravVFDeugpJU5YI42DJYKBT4iCvlwCQN6xO6fEUFezQowqjF/zSJ+Y6lXnwSmTHVyrlHCXzL9qUaFoUQZBKqe2F+xYFouOimVAyMqyKtzAaAApvZQn3EaSwxgbaJUvWdonOhyzcVZgR+yRqnk3EO2J9xltUwEzQi1FuTNJQRuUQCYVkAlX1x+Fdk3zJBAvUnJC6PV7jJNAXVfQYlq9fv+4IAqqqwva/jNHpeintUTJWIgZsRggsDz86snwEprsDlXRRNe5r3H4/rHhpd94XFAXimnIk9LAySYF5YclEnD5AY/ARGqOXVEypAounubWuTVmQXQ5gewPsw7iyVlcFq478l5ffgWNuRGd8Fal2AI+j5Na8cVuOCsVe7HaB9YznkX5A5UcSZaRTUoCsCsAoUHZp1abK4E3blJElFGU6A4RFgzIJUO3deF+qlw3+faZUv7FqiMJE3FkirSTDZlolXIQF88os0JMDwO7bsogyiBKY8zz43d7UdnBrR3phmZlWZtGFKIuafWS4JMZnA38axXIQFQA+n7n+a8RForkOMwyATF22d5cUBDkILjIO06sIZruIG8XGf6AG697gdY5XFJDPBJUyZaBRroxWOgds5PLzE4kMqKTfS3+t62xkpHI/ABzJkBpAZaxSMytLC+XmZ+HEAQigUx0AR6fX6OI/B580c0YU/pvAUj+BlJr03EsqpuyOrabxUgdUy9WJsBRQGFDKjZMaMKJWj+Rlo/QV1/KOcxqKwmUubsNo7A37QPV3nuRwx+JbUAmfNslCxkg15bZ5fxZzADumCpBBaoCvauFhAUKAdQ5sFK8XwWA+6tahAir7wC5KuLAWYYqCP44TqpHw+gQEgW+IQftKpEM7DVdgDlWd29ZQ3DEKgMVkooMQEMxnnHlB6/86VgdSbBZepcsTP9Y+Gn+7QsGA1fZG79lG+XSaAm+aegmraSCICKkwETlqnTAm2vJOQIGMR1EWqWLSPHenOOwPPm1XPBZXwRiP8tkyhsAAztyKDI2t/zqlahu04QVbkKy9Bt9sy1EnQvnoHFKchxyKL2YHByrOzxOQKaAHw+BgC2Vi9nrRfx5X6+q+FzsqOCeqZRLE2yB/nraGK0yhgyPrt+5FmzSWyzmhAA7yrZnC4Guex1gpfMRbm34LdJnvWHWbeSoe/Z506iTKxFhrhUQQ+jpFYUAO7c0t3qeYpAQIB2xhoCbcHV124X6lvZWF3Uq5istXEvMs9YjCpCFibLov5/EP4TaSkk6M/8mJS/iQZ8qjIeRhF385AEqwgBoj4E8GhLQDu5U+tWOP8a/SPy5uoud4k5zHOddyJYI4euHC5+kUhGr4oJMuoNYu/d23OIgI7juZ+RDK49yZhxJC0Xl4oq8GrlB2ldxM7ab9JoRg4eJczCGt059B05SFExaH0SbHwENpuflgnA9efqBp+6R9SlKqixbpEpveOqK/0PGWrISei03dalglqtj+q+dI4732aKJ/kMFEQCXKeHEIGb9aMjwGEmMpXa5W+YzwbKMmDtGIMrUaUmQ3eQR+aahajJBn9lyvFdr0BBveT70VI24tjsZ5iodirGuNUrnUrc2d/HUNcPREUUpnl1/g9Ngax0hq6N1QKYbCvKgVElmNfIQYpdtu6JDChSkWMr50jQkkfkIaDdUOS9GObwvZwZNzuIO9RnOriEEmM51z4BOrRpEjmWmApCciWck1LgXuDKyKDxGW/AW2KdsF55mQgK5I9RE6LcguSksPtDPvHapW4PwNJWRhlb+O94XrVRdEEnSBf6GVm2rPV40hq01rd4U1sgvFTjCm3AV+uyxozwE33cotpjGEZ6q1x32qPTBXwGYCphCGIFWUPVpqwgjdGmOgvBaNE8VlEyXKZbqV2fmDnD95zIpXs2CNxQJMzTGSsODHlsyEFmRMZSzGQpcPHrbd7mvRMWTOFRetQwG2YhGEY5Q5gsyIl2Mi7Hg9OkJMYrFIEHy18RxtOPkrnJdw7lRFToxQOC3/CiPMmkqYzrqNy6spbKGeLtNtU2FrJiGSWdqr7wFGtpjWGQiZyExyTGxEMr4KAv7leHaDCEYsOEXwh1b8IIwrh0rCjBxYRgt6SoekhH1rh4uq9x4ZHXB/JgRRML63lcobR2mcknXVkOkjMiLMmHONcGW+llWfSr2vSk4nWG8RflxWQG8DGtiSAiGpz+FS6sx+qw9yI2QwLuEg4vwEOrgINiTtQpM7xwVgg92AgOidPIHMwxRiu51hYs3Tc63WjSKLmnEYHtcqjtnEBIwsTQDAmqkIdWCou/Ow4SMYyj3ikUQjOudS99rcYkEbOtPyAzHcb0rFZuBWpO6V6C9VuOqpMcja2vQOSRos+zFx8cDxEFbjUHpTZcmDJL1DsHzSk0RSlfVeXEPVJXSCsB8DKdTSdVjIxReaAAhKzG4rKnd3lb9TWkLCK2gLucw6vSpCtjxdo4B7HtfIpRuigBYsGCuKfwe9Io3wL+mlKiv43qBqCo9GLUijzY1vWy8wO6HBVySzXDQwcTFQAL7cKPz+JIkEUm6nqICYiWcJ6SZaKGH6obKWiReBwRakWdIcv3J+YHGbVxJPCP4952BMtGRD2i1tiyBlxSFZthKHOcSQZ1tAgAVz+lBMPgCReepwdgH93tk+lgvRlRAnS8njRtDomTQ5hq0PRgrvIH4gBxRwPkH+OxLQrH7l/rzUorUZTFPCrCB/3bbEANPrjISvvt6p+0bWyHg1duQT5CVxC1KMuLiTPref5Y7Kc+GxX4cPx8zCLOMfmUUivSlRYBVKJFVOQ5yU1VGQ7f1sz5GFgDyXGleZmFXTlPW6ZjBkEMMv5WRx11RcJiS6qo1GFbBTwkU9/TOEuPJ0qRrp49ERAxDuoomUOlixwj3L6y0QwCNOauFuTp8qbt9PuMHuOyiTla3LiZBnrkTkAsj/HQ3ugbqPqtSARYGRWBI3CQl+5RsNSiSMEfIAZGAj/hb8mQBBxSAWPB59VCqVxTvvB3c9Dn6uF1jIeebK5dWYIVxTIyHouhB9q0mVYVe/RbGv1UYg3SlYzyXJT4dcwq5w1q4JVI8qubCafzBpzPp7gQaEuwomi4jYtAgZXRQvvsWKFgqMrVU+3KMnQr+XlRh3sisFDup4IN25oap4NyQDPURv17euaLQuC+CeRiklCFxVP3YyBQ6dopVYQtYLDQDGk4qcqK3Fir4VJLB2biA/SxugZRYHqKfgOpqtyhFXlyVRqTd06IKuwG5Bxt6ICusums2s2FtrCHoCrbtCejMxZ7Uo4EjfCVCNPxk02+nHE2mbL79erX3bwM6+YASDoLWev6AtVY2NGRrDoQAtMHFOhHVPE4e8KoYCS8WkcDKq3SVuspaspySg+tXpM4A2tS5TorZCM5pg1T67z1AoQYPp0gUO1NpXi5N0t7qGpdatfIoE00SIiIZlfwobu31YulSRWxAiTYR1T/2tvFMlMLIaNmzqYuGj9V6yRocCmZxQubFHAVoR7FOGYuSFVD1WdcUkOrR2Nwz5UQmJFWm/mxOICG3GOpSHEQc3ZP26vKc7x0cwQPnYUlMcbCYQ85PWyOKi1/eu53VA2t7qxYtzEZngj2qQdeUr668ERTVNpoSxuuIfNsj5pf8wsdiobRa9dhaktPh5gUo9Ikj3p1bz8QsefyKVMpjgC31F8Ymetn6JfWaiWVy2zMwKIhtkHHgUI5alhz++JQ5R1n9Whyt3JaVEaU0DSky6GNoCbWrF10yajiNOiWAgVHL1SEfC0CVtigce2wH44Tf1VG9WhBCOxsBZBHIocp8fm+bs+UA/AKui1oD/ItT9SKimbIteeVXUSgzmbZLKqGhA0f7xEBkupjpG/zLMZU61q2E+5i+RPIdwYvkugOKU7YN2SI27mC0QQg2xMyGR+Az4oaAlyWh1WoVyeikp0HYSLr2+CNxhQLhUDT9hhZgvpqnCdxEQE+21sSMmsQ2OcOgWPcjnUxN1KgugotvLJYkIDI9nWPuRNo9VCKqroaAc0n+6o4BVengqMuYgic4d2tFgxxNY9AHWhnNMWuwAupUqVp9+9AgPik6F2fPl7QzlZELNQxikDMQLYzCEATh5MLFbsDAjoagEKs+lEjMF6DgH4V5FPNfgNd3GThq3xfYjtBoIoty2EOAX9ZyBSzlBJD1qobBNIrECBiY8C330O/lPpT7Legv2KqxHOGVjZGq2boGkXgFNAVuZ3tXdYGUSEEivchAK1cjcQ/mwT90zqGwPZaBA4RLXRGAW2Kp6lq8S0UkBDyKR33lBgHe1xEIFlgoagMNBqBQMNyqwB8p4rU6NUItJgI59osoOeOLKSwOl1ioQUhblgRXtW5EGu3zXhjYhJRXmGJ9Vp1EwRQ/K8W4rgabZjZ2GMaBspzNcpy0yhd2gYUYCymcaquUaMCAyeus11H7ANABK5WozFDNloE3AXGduLkUjIRktBe+y14owyF4pI7jWHxgFmDo3Y/mMmCRM3p1JAtuRIMduP5VweRYuhKJOT+nsIyPttydJEuBzS63G3THi0lKAiBS67Ezgh11OuOER+6iiehAoXvYxYW3THdIrI0VmeJOnOVvrP+zaTli7g18p25XRhjXnCnFVN0EM+ETq5Oo9dZ+IxK6HxRNCvBmO7icu503lNBR3Q43UBmvTLxs+50Qe60DWiiYcOErxhl0NmEsDoD1GbhM5yL9DR5iFJm1fbQiLbIWy+gqYvaf5+6TTTRgOZgW4zuKKQ8XRtSDmZXaBhrk80SWeqH0E190vI1eTTUJbO0b6X6+ID+91azSWTI23xISQl2CurHLFZfOp69Ghq0KbsignwbBV8iC2+nT/PJo9mAJT9FwQMRn5kULj/vdGELQf2egvrHaa06llZxIVqqC/Q8QI5MsZzcfiyZV2CyT03zrsJmhYI3UHJ6MunuOpuk2GfTKi4T+uIltrqFWNs0CqS207NKPRfluKU6wWQRMFJrJ5bsCLAqsvT7Om3rHDRnbvLTVOSQl4KSILH1GpYM5mNtrGy7ZW+zICrmVm9PpRjT1ix0nLA6u0+qvs+2AzifuJy8LjGllebeVsaYEuKuzPe2+tNu3pL5O78GbHLdZqdoBV9nESdURG9oKsWIwJY+k0Iwvx2Z2qGws06zkozpd2mL9Q86ve4V/iLpdS2+Wc4bu70KNZejGZriIL9MQsDpxqnvbTrH/fS6XnFM62KlFbccR9PrNmaC9LpX4NjPFDi0U1ywQNEMfuWlo2pYNnlZdWjObDGQhdtGdEooWWQwy50THTKgZ5emxXyZsnlUCNzZKusYu7NKdJtZS493i+kaT5KmGLEUkIVOQ9NWhof2xsfA+FN68YfbE6RXF1xgAd0r4Epu44Ujq4TWusgn4t1aus1MLciWKnDN6BbZ60Rv6oLqCOVx4rdz3fjjSFPUXoHWFfk8DUldmR0U+US0yFda1+2LQuCLletzKT5S3QjWWsUy0McNe2M69Y9p+dRfsfHvNBlsvAmPcCIAmoeJfW7XseqrJF5mHWxXAZRZqdDN8miRTGt7SDfDZjw3YaE/qZUFKRh9o1tkU0UgtS2zctoM5HZa7usCdQwlXaHVD5T3o4Xu2pPhG9NqMLMPjVoNniAOyNW1LW0ntwZM57SfdPR1prNz6Ao96v4hKcUIepiZbmlmeoKTDgd2Ac/bXaRbtCHxVXW9o6bZYx8XAk/bM7iOnPMnOQjU31715ZhT9HWmyQTs5zab8+HfTPpurnkCQJoX4mCr+qQt4s0eriL5giz0uiAEpt1mkpowXuPe+DlKWhtMULfT/a9Uxm8179HtJ+veUbsNo6QicSgEogy2VMtps7+nWbQI/HH92TQ8zbXMRXuOjqPwGp7wFZ0KvyDlMkKNYgh6HrjOhyGIRSCodquDFHUFCORjmo7ASmhS4g1PhY1mHrBjSwvBGG82iLacVX3mdkGn1EvTKoMjQQbqovBD+6YmcT3WSo7IT7PKqs78OQH8MNbQJ5RVB0FJwWjLmbfU1HJ263c8RZv+pgEFMOFTUneg459S3f7Z8GpbZ52KshoVBvrMmBdBE0djrXkbi/eLHjsAAbF40590zE5Nf6Zxt4wr0liziaI8K3pqQTNtl9QvxxMVFLKm7qWPb924AKWRqQe/1aC8q6nRhWaqYF9yEW2YrMP2b9f4WsR5aPoYoRQjzyq3lxL11147k6xRYSw09olgDYpAqITL4iGeDDd39WaZRJHnxXGuT8dxkGl8Xd98djwUwVgGmwOVelNYFrny3E0P/iEwITIt6rwPn8OgoxdVlwonO2ytpvbAQQcaBcZODWdewmKm9djrkDatxwEPRTp7urAe1qd9V6cqfLUR+N5sUdfuclp2Uxe+3ebjAfbRVNTjTlvQic/avuzF2Ocy7AjkswxhOOht0n5fzDRPhyTghTLKabmtOhf60ZCAwc/4nFFeFF1XC72/g/r1uYlw+ixX4SUszRBCypOoFfO3cHgbIGQ2s484fFQD/ZGVsjwutvE2QMxfDY2X17MEgplLokpz8FW23hNkvFNNZDaUeLEbIMwWlLk9QNwQTXODAjWVQUzsb0FZzEInNFEmGITBhGiLrR8Ia4cn1qVT2Z333hYUv306msesveBrUIQeD8rVFXkdOj1uE9ASCu02CyfWMWUW+3RbZFnphS573G89I8JPSbgJyGzDOs5tRMSBC6b1s1TAF5MWQ0MEtbLbpSm24TYs/UCwWmqB1Nq6rbB8pselcD6nvw3LbISb3YkovOQUFyxegNVDT2Ej3FN0I1xNG+EmY51YkbatkkuFiLMeXRZpPgl2YZnRAHYrYvj7c1Ua9E7W/fnYGGVk/a2I7WCnl4dbEYszwFiDtSBRWhneZ/Gt9d4KvwQIbDY/7Ux4FK0JHCdGbuBnwtmwPY5tMptBMxgG0J26ijaD2jnlsVM6lB0WSTJtKp8hQEuO6HNsO67M5kgglgruvByFFDlt9YaBefPbcRvYiHDexdceJt5CtNXU225ud0SvzFhv2hBdZXMdYnO7lDFrBM1uXgaRDXU13RBdwIbohhX46fLcvblX+XvSf91MtqRrTUok2McLianpoj8jj04I7hstDOD34Jb0OtySzs3U4aW65SGIEqIEaM62pK+fN188EszuyZ9RkWyfe1/jbaHW2z+dw/C9QrTjfMijKsa2AixNJSAJ8CYXTscyyCyd6zYX2fzMqsbbXtVSp0ku3eaYp7FrqV6W427FeW4kMGW8mu9NuLmZHYxRZLMrDXXs2aFDVnTaHkd2BGDkfd/R4kKHOsTw9cz6zw/G2Dvu3v31eXM+miSYC9DNSldc/qStHMD3a86Ev+1BqXX8ywBpMvj+qR/i0sS3c6NJ/JEp/sw/fzjMn9y+9JmO/24OAxd+t9Ta0HhtcPhuIB0G0w0wYzU3fGx2OAyNqZIuEDgfz7OhvRB6YEd8914Vx8Db5FDofWdJZ1dhzNoSBxYme+W1HQQMx9uej99mtP7FXCncBjgv8fE8yqd7203vjWJwPv3V4xfTsAFNGq321jrb2r6Hw3b6NAdTd4aBnB+QRL0EpEIf5gYk2RFVxQIT4ab36UC1vbdJw6THXXWu62WS2y6WOlXeEGPyrBhCYVqRLDAQgfQajJpbhWP+UJUe0/kZT25IWGjjKleKzUTDzI4OgKsvvNFJphDositeY8MM3XVulTTL0pAw5VB88RiuSuZXI9AUoF6lp49yvSE604WzJ4+fCtMQwvK+nUQTs7ud9NzBI0nw7TwCJksXTKZL4qkltyMdkuUn39VWPidNdAVpbvsC62DZiHBbDksq3xYsDsrT8yLFuQTHRhXSnKqt/kpc24VZCLt73gbNWd+nBUWnHAHGCWcN9RRluGEFytrCb2FYGFVYOK1iB3rMIWCmxAzZghiYLIQ+8aPeTva5Mrnf/2FP9gBsrgpolOjmoqau2HSgioo3zSpbmgzd+jNTf73dXDOu8+K4UWJZfRAHc4daMeV62hYBgdSvupzqOn3PNTsUByikGgq26cK4TlMcmZ1aOzswtcuWB9bSwFQaweB3ckBWUSmhQWNfUW0N3QCMGGHLKww9M3t2h3x5YKqe/CuSJD75ODKylsyZlpz5kcF6ZG3NAhS6FLdbuulHVVG3eyG2NkzihTIkVUu5aBg16pgx7hx507OvGVmraOTPTF3ax2mGBh8nJdBCtPkUdd9uMX40uCD3LBzqEUwu3n3dbN4ztllk6fzMP83xlCfxU0EtxZBTmazOvSs9tnl7WHhB5YtidIr/0uDsw0UM3OBs16ckO9j61p5VpUKVxoROEtXsIvw6irp6cPZ08nF2SC6joIzXk8mwHPn5hCfpnwDB5KhHly8eRmVO/uBzArwwPP6Nhq8Xl2kwHR7vZYpmwLLD47fLZ2kZ+KW2YO8YHr9+/vy68wLMxR3ZyfL4/gnwB5uhq/bLeWCmD+4hBfq+8f1gz/4n8TEYkwtJ58FMJaCjBeUUDTzxtCrNAQr5xQMUuA8/KKD/fN8RFvYICI1Bd/nQCWFPCrRHWIxwgsVYnN5/hIUeNm3g//t7j7DwDhEprj2E48pDRK46PFEfnKTdjW85RMTDoL7+GJRk6RiXfHKu7MI16lfqo3S+6RgXD4P23ecYRQ7SkdcfpGOOAtJEX4T/uqOMxLuPAvqeKzyM6TuOMvIOk5JbbyLhj73YmPknTzRL/H/NcV7aHtjjsOofTASZTw4k+8v3HOeFrqk+UK2eHNb2Y5a/Nocj0lua+7fvO1DNP9JOmN1A4w8jgj1X0Fidu/XzpUP53nGooFYO3tmRH3vhOQqBunu84pDWq451fLTR6+QY1Y/lnvDUvI861pGUkRYE7o6//FhRgMMgJocW3v/jgw7WREF4u3cpBHMsrvxA8PPJuaDAPted2H314bLmZGhuTzdNu49hJF5vpwemNg+frjhT853H+74aIkjLR9kln/4axe8OC3ZG5m79wcf70gHL9nhu4Y4ULr+Lk9i+cuCbFgpY/uuPrH/HEde367/cu7Kqd0D3N56ybAfLheC/Z/nff8j4y4OHgnt7Vb/3mO6gIcFvYLl/fcfyf98x76Lyj2q/EA2fN96473rB/cPLu5b/vQhAKXP9j7vEnVRfBuEWNdksBwqiNpGxoZ5TBDulO2836x+JAPLR3x0KdryjDb1UTD9i+BJ2jmKIA6FaFtzun464e3x7H/d8GwLIR693Oy+nUgVQ6QCyzKFbqCiK06mrYGxTmoVNOJkbTGjAv/5w9+9BgFD46qGQ8EMXn9gfxvT+L9J8dNA3ycPj+krL+xEIEAr//fjgNaRAi1CZxoCNAV8cgq66+xeoDX1e/34IrIlZPykyNL52aYu8TOOLrlkrr+pAW8Hivypf5fYb4fhmBNakL95e7gMcAAslrB0yvZ8XwsN0pqmJJtndvZjV+P0RUOsGKvvr4xQHrXY4bhZS1yA5j/VTE/TP3wP+dyKwXn++BRzeXu4ekqS52gyrO3cPj7+gk7j5PgC+FwH0kdB0flVI7Ka74tlZph1+v7t/fMGe7e+G/kMQwIPACJS3L4939w+7+aXfPdzfvXwhCbp5/ohXfwwCmhB/o5/+9Pqi8FCIqAuAVtfDw/393ePL66+E783NZvNR7/0/mgNpsvjRfpYAAAAASUVORK5CYII="
FCA_LOGO_BYTES = base64.b64decode(FCA_LOGO_B64)
FCA_LOGO_SRC = "data:image/png;base64," + FCA_LOGO_B64

# --- KONFIGURATION & SETUP ---
st.set_page_config(
    page_title="Alsterbrüder",
    page_icon=FCA_LOGO_BYTES,
    layout="wide"
)
try:
    st.logo(FCA_LOGO_BYTES, size="large")  # Logo oben links (braucht eine aktuelle Streamlit-Version)
except Exception:
    pass

# --- HTML-ANZEIGE (Taktikboard, FUT-Karten, Skizzen) ---
def zeige_html(html_code, height, auto_hoehe=False):
    """Zeigt eigenes HTML an. Nutzt st.iframe (neue Streamlit-Versionen)
    und fällt bei älteren Versionen automatisch auf components.html zurück.
    auto_hoehe=True: Die Höhe passt sich dem Inhalt an (kein Scrollen, kein Leerraum auf dem Handy)."""
    # Durchsichtiger Hintergrund, damit der Baustein im hellen und dunklen Modus passt.
    # Steht ganz vorne: Bausteine mit eigener Hintergrundfarbe (z. B. Druckansicht) behalten ihre Farbe.
    html_code = "<style>html, body { background: transparent; }</style>" + html_code
    if hasattr(st, "iframe"):
        st.iframe(html_code, height="content" if auto_hoehe else height)
    else:
        import streamlit.components.v1 as components
        components.html(html_code, height=height, scrolling=True)

# --- FUSSBALL.DE (Liga-Zentrale-Seite) ---
FUSSBALL_DE_MANNSCHAFT_URL = "https://www.fussball.de/mannschaft/alsterbrueder-1d-jun-a1-alsterbrueder-hamburg/-/saison/2627/team-id/01DNB4OGRK000000VV0AG811VUHA37O7#!/"
# Hier den Code aus dem fussball.de-Widget-Center einfügen (zwischen die drei Anführungszeichen).
# Leer gelassene Einträge werden nicht angezeigt.
FUSSBALL_DE_WIDGETS = {
    "📊 Tabelle": """
<div class="fussballde_widget" data-id="464a94e7-53b6-450b-b0b0-c7ddb1a0cc68" data-type="table" style="width: 100%"></div>
<script type="text/javascript" src="https://www.fussball.de/widgets.js"></script>
""",
    "📅 Spiele der Mannschaft": """
<div class="fussballde_widget" data-id="5ef2a6f4-47a7-461e-8051-bec83af04d16" data-type="team-matches" style="width: 100%"></div>
<script type="text/javascript" src="https://www.fussball.de/widgets.js"></script>
""",
}

# --- DIAGRAMME OHNE ZOOM (auf dem Handy kein versehentliches Reinzoomen) ---
def zeige_diagramm(fig):
    fig.update_layout(dragmode=False)
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    st.plotly_chart(fig, use_container_width=True, config={
        "displayModeBar": False, "scrollZoom": False, "doubleClick": False,
        "showAxisDragHandles": False, "include_mathjax": False,
    })

# --- DESIGN: Vereinsfarben Violett/Gold, funktioniert im hellen und dunklen Modus ---
# Farben passen sich nicht über feste Weiß-/Schwarztöne an, sondern über halbtransparente Flächen,
# damit Karten und Rahmen in beiden Modi gut aussehen. Hell/Dunkel selbst kommt aus .streamlit/config.toml.
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Inter:wght@400;500;600;700;800&display=swap');
    :root {
        --fca-violett: #312783; --fca-violett-dunkel: #1d1754; --fca-gold: #FDC300;
        --fca-linie: rgba(128, 128, 160, 0.22); --fca-flaeche: rgba(128, 128, 160, 0.07);
    }
    .block-container { padding-top: 3.6rem; padding-bottom: 7rem; max-width: 1200px; }

    /* Kopfzeile mit Vereinslogo */
    .fca-header {
        display: flex; align-items: center; gap: 14px;
        padding: 14px 20px; margin-bottom: 14px; border-radius: 18px; color: #ffffff;
        background: radial-gradient(circle at 92% 0%, rgba(120, 108, 230, 0.55) 0, rgba(120, 108, 230, 0) 55%),
                    linear-gradient(135deg, #1d1754 0%, #312783 100%);
        box-shadow: 0 10px 28px rgba(29, 23, 84, 0.25);
    }
    .fca-logo { width: 58px; height: 58px; flex-shrink: 0; filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.35)); }
    .fca-title {
        font-family: 'Barlow Condensed', sans-serif; font-size: 1.8rem; font-weight: 800;
        letter-spacing: 1px; text-transform: uppercase; line-height: 1;
    }
    .fca-title span { color: #FDC300; }
    .fca-sub { font-size: 0.82rem; opacity: 0.8; margin-top: 5px; }
    .fca-mode {
        margin-left: auto; padding: 4px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 600;
        background: rgba(253, 195, 0, 0.15); border: 1px solid rgba(253, 195, 0, 0.55); color: #FDC300; white-space: nowrap;
    }

    /* Runde Auswahlpunkte der Navigation ausblenden (neue und ältere Streamlit-Versionen) */
    .st-key-fca_bereich div[role="radiogroup"] label div:has(+ [data-testid="stMarkdownContainer"]),
    .st-key-fca_unternav div[role="radiogroup"] label div:has(+ [data-testid="stMarkdownContainer"]) { display: none; }
    .st-key-fca_bereich div[role="radiogroup"] > label > div:first-child:not(:has([data-testid="stMarkdownContainer"])),
    .st-key-fca_unternav div[role="radiogroup"] > label > div:first-child:not(:has([data-testid="stMarkdownContainer"])) { display: none; }

    /* Hauptnavigation: auf dem Handy als Leiste am unteren Rand */
    .st-key-fca_bereich {
        position: fixed; left: 0; right: 0; bottom: 0; z-index: 99;
        background: #1d1754; border-top: 1px solid rgba(253, 195, 0, 0.25);
        padding: 6px 6px calc(8px + env(safe-area-inset-bottom));
        box-shadow: 0 -6px 20px rgba(0, 0, 0, 0.18);
    }
    .st-key-fca_bereich [data-testid="stElementContainer"], .st-key-fca_bereich .stRadio { width: 100% !important; }
    .st-key-fca_bereich div[role="radiogroup"] { display: flex; flex-wrap: nowrap; justify-content: space-around; gap: 0; width: 100%; }
    .st-key-fca_bereich div[role="radiogroup"] > * { flex: 1 1 0; min-width: 0; }
    .st-key-fca_bereich div[role="radiogroup"] label {
        width: 100%; display: flex; justify-content: center; align-items: center; box-sizing: border-box;
        margin: 0; padding: 6px 2px; min-height: 50px; border-radius: 12px; cursor: pointer;
    }
    .st-key-fca_bereich div[role="radiogroup"] label > div { justify-content: center; }
    .st-key-fca_bereich div[role="radiogroup"] label p {
        display: flex; flex-direction: column; align-items: center; gap: 2px; margin: 0;
        font-size: 0.72rem; font-weight: 600; line-height: 1.1; color: rgba(255, 255, 255, 0.68);
    }
    .st-key-fca_bereich div[role="radiogroup"] label p span[role="img"],
    .st-key-fca_bereich div[role="radiogroup"] label [data-testid="stIconMaterial"] { font-size: 1.55rem; line-height: 1; }
    .st-key-fca_bereich div[role="radiogroup"] label:has(input:checked) p { color: #FDC300; }

    /* Am Computer: Navigation oben als Reiterleiste */
    @media (min-width: 900px) {
        .st-key-fca_bereich {
            position: static; background: none; border: 0; box-shadow: none; padding: 0; margin-bottom: 2px;
        }
        .st-key-fca_bereich div[role="radiogroup"] { justify-content: flex-start; gap: 8px; }
        .st-key-fca_bereich div[role="radiogroup"] > * { flex: 0 0 auto; }
        .st-key-fca_bereich div[role="radiogroup"] label {
            min-height: 0; padding: 7px 18px; border-radius: 999px;
            background: var(--fca-flaeche); border: 1px solid var(--fca-linie);
        }
        .st-key-fca_bereich div[role="radiogroup"] label p { flex-direction: row; gap: 8px; font-size: 0.95rem; color: inherit; }
        .st-key-fca_bereich div[role="radiogroup"] label p span[role="img"],
        .st-key-fca_bereich div[role="radiogroup"] label [data-testid="stIconMaterial"] { font-size: 1.2rem; }
        .st-key-fca_bereich div[role="radiogroup"] label:has(input:checked) { background: #312783; border-color: #312783; }
        .st-key-fca_bereich div[role="radiogroup"] label:has(input:checked) p { color: #ffffff; }
        .st-key-fca_bereich div[role="radiogroup"] label:has(input:checked) p span[role="img"] { color: #FDC300; }
    }

    /* Unterreiter eines Bereichs */
    .st-key-fca_unternav [data-testid="stElementContainer"], .st-key-fca_unternav .stRadio { width: 100% !important; }
    [data-testid="stMain"] { overflow-x: hidden; }
    .st-key-fca_unternav div[role="radiogroup"] {
        position: relative; width: 100%; flex-wrap: nowrap; gap: 0 22px; overflow-x: auto; scrollbar-width: none;
        border-bottom: 1px solid var(--fca-linie);
    }
    .st-key-fca_unternav div[role="radiogroup"]::-webkit-scrollbar { display: none; }
    .st-key-fca_unternav div[role="radiogroup"] > * { flex-shrink: 0; }
    .st-key-fca_unternav div[role="radiogroup"] label {
        margin: 0; padding: 8px 0 7px; border-bottom: 3px solid transparent; cursor: pointer; white-space: nowrap; flex-shrink: 0;
    }
    .st-key-fca_unternav div[role="radiogroup"] label p {
        font-family: 'Barlow Condensed', sans-serif; font-size: 1.05rem; font-weight: 700;
        letter-spacing: 1px; text-transform: uppercase; opacity: 0.6; margin: 0;
    }
    .st-key-fca_unternav div[role="radiogroup"] label:has(input:checked) { border-bottom-color: #FDC300; }
    .st-key-fca_unternav div[role="radiogroup"] label:has(input:checked) p { opacity: 1; }

    /* Überschriften, Kennzahlen, Karten, Buttons */
    .block-container h1, .block-container h2, .block-container h3 { text-transform: uppercase; letter-spacing: 0.6px; }
    [data-testid="stMetric"] {
        background: var(--fca-flaeche); border: 1px solid var(--fca-linie); border-radius: 14px; padding: 12px 16px;
    }
    [data-testid="stMetricValue"] { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; }
    [data-testid="stExpander"] details, [data-testid="stForm"] { border-radius: 14px; }
    .stButton > button, .stDownloadButton > button { border-radius: 10px; font-weight: 600; }

    /* Handy */
    @media (max-width: 640px) {
        .block-container { padding-top: 3.6rem; }
        .fca-header { padding: 12px 14px; gap: 12px; }
        .fca-logo { width: 46px; height: 46px; }
        .fca-title { font-size: 1.4rem; }
        .fca-mode { display: none; }
        /* Rechts unten liegt beim Hosting das Streamlit-Symbol: dort Platz lassen */
        .st-key-fca_bereich { padding-right: 64px; }
        .block-container h3 { font-size: 1.35rem; }
    }
</style>
""", unsafe_allow_html=True)

# --- RESPONSIVE SVG-VORSCHAU FÜR SKIZZEN ---
# --- SICHERHEIT: Text und Skizzen vor dem Einbau ins HTML entschärfen ---
def esc(text):
    """Macht Text (Namen, Ergebnisse, KI-Texte) sicher für HTML: < > & " werden harmlos dargestellt."""
    return html_lib.escape(str(text if text is not None else ""), quote=True)

def bereinige_svg(svg_code):
    """Entfernt aus einer Skizze alles, was Code ausführen könnte (Skripte, onclick & Co., javascript:-Links)."""
    if not svg_code:
        return ""
    svg_code = re.sub(r"<script.*?</script\s*>", "", svg_code, flags=re.IGNORECASE | re.DOTALL)
    svg_code = re.sub(r"<script[^>]*>", "", svg_code, flags=re.IGNORECASE)
    svg_code = re.sub(r"<foreignObject.*?</foreignObject\s*>", "", svg_code, flags=re.IGNORECASE | re.DOTALL)
    svg_code = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)", "", svg_code, flags=re.IGNORECASE)
    svg_code = re.sub(r"(href\s*=\s*[\"']?)\s*javascript:", r"\1#", svg_code, flags=re.IGNORECASE)
    return svg_code

def render_svg_responsive(svg_code, height=340):
    if not svg_code or "<svg" not in svg_code:
        st.caption("Keine Skizze vorhanden.")
        return
    svg_code = bereinige_svg(svg_code)
        
    # CSS-Wrapper: Erzwingt flexible Skalierung auf 100% Breite ohne Scrollbalken
    html_wrapper = f"""
    <div style="display: flex; justify-content: center; align-items: center; width: 100%; overflow: hidden; padding: 5px;">
        <style>
            svg {{
                width: 100% !important;
                height: auto !important;
                max-height: {height - 20}px;
                display: block;
                margin: 0 auto;
            }}
        </style>
        {svg_code}
    </div>
    """
    zeige_html(html_wrapper, height=height, auto_hoehe=True)

# --- VIEWER FÜR EIGENE TAKTIK-SKIZZEN (JSON) ---
def render_taktik_viewer(json_str, height=390):
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {{ margin: 0; padding: 0; display: flex; justify-content: center; align-items: flex-start; background: transparent; overflow: hidden; width: 100vw; height: 100vh; }}
        #board-wrapper {{ width: 100%; display: flex; justify-content: center; transform-origin: top center; }}
        #board-container {{ position: relative; width: 550px; height: 380px; transform-origin: top center; }}
        canvas {{ position: absolute; top: 0; left: 0; }}
    </style>
    </head>
    <body>
    <script type="application/json" id="taktik-data">{json_str}</script>
    <div id="board-wrapper">
        <div id="board-container">
            <canvas id="pitchCanvas" width="550" height="380"></canvas>
            <canvas id="drawCanvas" width="550" height="380"></canvas>
        </div>
    </div>
    <script>
        const pitchCtx = document.getElementById('pitchCanvas').getContext('2d');
        const drawCtx = document.getElementById('drawCanvas').getContext('2d');
        let shapes = [];
        let template = "Plain";
        
        try {{
            const dataStr = document.getElementById('taktik-data').textContent;
            const rawData = JSON.parse(dataStr);
            if (Array.isArray(rawData)) {{
                const metaObj = rawData.find(s => s.type === 'meta');
                if (metaObj && metaObj.template) template = metaObj.template;
                shapes = rawData.filter(s => s.type !== 'meta');
            }}
        }} catch(e) {{
            console.error("Fehler beim Parsen der Taktik-Daten:", e);
        }}

        function drawPitch() {{
            const type = template;
            const w = 550, h = 380;
            pitchCtx.fillStyle = "#2e7d32"; pitchCtx.fillRect(0, 0, w, h);
            pitchCtx.fillStyle = "#388e3c";
            for(let i=0; i<w; i+=50) {{ if((i/50)%2 === 0) pitchCtx.fillRect(i, 0, 50, h); }}
            pitchCtx.strokeStyle = "#ffffff"; pitchCtx.lineWidth = 3;

            if(type === "EinTor") {{
                const goalLineY = 350, penaltyBoxTopY = 200, penaltySpotY = 270, centerX = 275;
                pitchCtx.strokeRect(30, 30, w-60, h-60); pitchCtx.strokeRect(100, penaltyBoxTopY, 350, 150); pitchCtx.strokeRect(180, 290, 190, 60);
                pitchCtx.fillStyle = "#e2e8f0"; pitchCtx.fillRect(215, goalLineY, 120, 16); pitchCtx.strokeRect(215, goalLineY, 120, 16);
                pitchCtx.fillStyle = "#ffffff"; pitchCtx.beginPath(); pitchCtx.arc(centerX, penaltySpotY, 4, 0, Math.PI*2); pitchCtx.fill();
                const arcRadius = 85; const yDist = penaltySpotY - penaltyBoxTopY; const intersectAngle = Math.asin(yDist / arcRadius);
                pitchCtx.beginPath(); pitchCtx.arc(centerX, penaltySpotY, arcRadius, Math.PI + intersectAngle, Math.PI * 2 - intersectAngle); pitchCtx.stroke();
            }} else if (type === "ZweiTore") {{
                const centerX = 275; pitchCtx.strokeRect(30, 30, w-60, h-60);
                pitchCtx.beginPath(); pitchCtx.moveTo(30, h/2); pitchCtx.lineTo(w-30, h/2); pitchCtx.stroke();
                pitchCtx.beginPath(); pitchCtx.arc(centerX, h/2, 50, 0, Math.PI*2); pitchCtx.stroke();
                pitchCtx.fillStyle = "#ffffff"; pitchCtx.beginPath(); pitchCtx.arc(centerX, h/2, 4, 0, Math.PI*2); pitchCtx.fill();
                pitchCtx.strokeRect(100, 270, 350, 80); pitchCtx.strokeRect(180, 320, 190, 30);
                pitchCtx.fillStyle = "#e2e8f0"; pitchCtx.fillRect(215, 350, 120, 16); pitchCtx.strokeRect(215, 350, 120, 16);
                pitchCtx.fillStyle = "#ffffff"; pitchCtx.beginPath(); pitchCtx.arc(centerX, 290, 4, 0, Math.PI*2); pitchCtx.fill();
                pitchCtx.strokeRect(100, 30, 350, 80); pitchCtx.strokeRect(180, 30, 190, 30);
                pitchCtx.fillStyle = "#e2e8f0"; pitchCtx.fillRect(215, 14, 120, 16); pitchCtx.strokeRect(215, 14, 120, 16);
                pitchCtx.fillStyle = "#ffffff"; pitchCtx.beginPath(); pitchCtx.arc(centerX, 90, 4, 0, Math.PI*2); pitchCtx.fill();
            }} else {{
                pitchCtx.strokeRect(30, 30, w-60, h-60);
            }}
        }}

        function drawArrowHead(ctx, fromX, fromY, toX, toY, color) {{
            const headlen = 13; const dx = toX - fromX; const dy = toY - fromY; const angle = Math.atan2(dy, dx);
            ctx.fillStyle = color; ctx.beginPath();
            ctx.moveTo(toX, toY);
            ctx.lineTo(toX - headlen * Math.cos(angle - Math.PI / 6), toY - headlen * Math.sin(angle - Math.PI / 6));
            ctx.lineTo(toX - headlen * Math.cos(angle + Math.PI / 6), toY - headlen * Math.sin(angle + Math.PI / 6));
            ctx.closePath(); ctx.fill();
        }}

        function redrawAll() {{
            drawCtx.clearRect(0, 0, 550, 380);
            shapes.forEach(s => {{
                drawCtx.strokeStyle = s.color || "#ffffff"; drawCtx.fillStyle = s.color || "#ffffff";
                if (s.type === 'dot') {{
                    drawCtx.beginPath(); drawCtx.arc(s.x, s.y, 11, 0, Math.PI * 2); drawCtx.fill();
                    drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 2; drawCtx.stroke();
                    if (s.label) {{
                        drawCtx.font = "bold 11px Arial"; drawCtx.lineWidth = 3; drawCtx.strokeStyle = "#ffffff";
                        drawCtx.strokeText(s.label, s.x + 8, s.y + 17); drawCtx.fillStyle = "#000000"; drawCtx.fillText(s.label, s.x + 8, s.y + 17);
                    }}
                }} else if (s.type === 'line' || s.type === 'dashed') {{
                    drawCtx.lineWidth = 4; drawCtx.setLineDash(s.type === 'dashed' ? [8, 6] : []);
                    drawCtx.beginPath(); drawCtx.moveTo(s.x1, s.y1); drawCtx.lineTo(s.x2, s.y2); drawCtx.stroke();
                    drawCtx.setLineDash([]); drawArrowHead(drawCtx, s.x1, s.y1, s.x2, s.y2, s.color);
                }} else if (s.type === 'curve') {{
                    drawCtx.lineWidth = 4; drawCtx.beginPath(); drawCtx.moveTo(s.x0, s.y0);
                    drawCtx.quadraticCurveTo(s.cx, s.cy, s.x2, s.y2); drawCtx.stroke(); drawArrowHead(drawCtx, s.cx, s.cy, s.x2, s.y2, s.color);
                }} else if (s.type === 'text') {{
                    drawCtx.font = "bold 15px Arial"; drawCtx.shadowColor = "rgba(255,255,255,0.7)"; drawCtx.shadowBlur = 4;
                    const lines = (s.text || "").split('\\n');
                    for (let i = 0; i < lines.length; i++) {{ drawCtx.fillText(lines[i], s.x - 10, s.y + 5 + (i * 18)); }}
                    drawCtx.shadowBlur = 0;
                }} else if (s.type === 'utensil') {{
                    if (s.uType === 'ball') {{
                        drawCtx.fillStyle = "#ffffff"; drawCtx.beginPath(); drawCtx.arc(s.x, s.y, 6, 0, Math.PI * 2); drawCtx.fill();
                        drawCtx.strokeStyle = "#000000"; drawCtx.lineWidth = 2; drawCtx.stroke();
                    }} else if (s.uType === 'cone') {{
                        drawCtx.fillStyle = "#ea580c"; drawCtx.beginPath();
                        drawCtx.moveTo(s.x, s.y - 10); drawCtx.lineTo(s.x + 10, s.y + 10); drawCtx.lineTo(s.x - 10, s.y + 10); drawCtx.fill();
                    }} else if (s.uType === 'pole') {{
                        drawCtx.strokeStyle = "#facc15"; drawCtx.lineWidth = 4;
                        drawCtx.beginPath(); drawCtx.moveTo(s.x, s.y + 12); drawCtx.lineTo(s.x, s.y - 12); drawCtx.stroke();
                        drawCtx.fillStyle = "#000"; drawCtx.beginPath(); drawCtx.arc(s.x, s.y + 12, 4, 0, Math.PI*2); drawCtx.fill();
                    }} else if (s.uType === 'minigoal') {{
                        drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 4; drawCtx.strokeRect(s.x - 20, s.y - 5, 40, 10);
                        drawCtx.strokeStyle = "rgba(255,255,255,0.4)"; drawCtx.lineWidth = 1; drawCtx.beginPath();
                        for(let i=-15; i<=15; i+=5) {{ drawCtx.moveTo(s.x + i, s.y - 5); drawCtx.lineTo(s.x + i, s.y + 5); }} drawCtx.stroke();
                    }} else if (s.uType === 'minigoal_v') {{
                        drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 4; drawCtx.strokeRect(s.x - 5, s.y - 20, 10, 40);
                        drawCtx.strokeStyle = "rgba(255,255,255,0.4)"; drawCtx.lineWidth = 1; drawCtx.beginPath();
                        for(let i=-15; i<=15; i+=5) {{ drawCtx.moveTo(s.x - 5, s.y + i); drawCtx.lineTo(s.x + 5, s.y + i); }} drawCtx.stroke();
                    }} else if (s.uType === 'largegoal') {{
                        drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 5; drawCtx.strokeRect(s.x - 45, s.y - 10, 90, 20);
                        drawCtx.strokeStyle = "rgba(255,255,255,0.4)"; drawCtx.lineWidth = 1.5; drawCtx.beginPath();
                        for(let i=-40; i<=40; i+=8) {{ drawCtx.moveTo(s.x + i, s.y - 10); drawCtx.lineTo(s.x + i, s.y + 10); }}
                        for(let j=-5; j<=5; j+=5) {{ drawCtx.moveTo(s.x - 45, s.y + j); drawCtx.lineTo(s.x + 45, s.y + j); }} drawCtx.stroke();
                    }} else if (s.uType === 'largegoal_v') {{
                        drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 5; drawCtx.strokeRect(s.x - 10, s.y - 45, 20, 90);
                        drawCtx.strokeStyle = "rgba(255,255,255,0.4)"; drawCtx.lineWidth = 1.5; drawCtx.beginPath();
                        for(let i=-40; i<=40; i+=8) {{ drawCtx.moveTo(s.x - 10, s.y + i); drawCtx.lineTo(s.x + 10, s.y + i); }}
                        for(let j=-5; j<=5; j+=5) {{ drawCtx.moveTo(s.x + j, s.y - 45); drawCtx.lineTo(s.x + j, s.y + 45); }} drawCtx.stroke();
                    }}
                }}
            }});
        }}
        
        function scaleBoard() {{
            const container = document.getElementById('board-container');
            const wrapper = document.getElementById('board-wrapper');
            const ratio = window.innerWidth / 560;
            
            if (ratio > 0.1 && ratio < 1) {{ 
                container.style.transform = `scale(${{ratio}})`; 
                wrapper.style.height = (380 * ratio) + "px";
            }} else {{
                container.style.transform = `scale(1)`;
                wrapper.style.height = "380px";
            }}
        }}
        
        // Der moderne Lebensretter für versteckte Elemente!
        const resizeObserver = new ResizeObserver(() => {{
            scaleBoard();
        }});
        resizeObserver.observe(document.body);
        
        drawPitch(); redrawAll();
    </script>
    </body>
    </html>
    """
    zeige_html(html_code, height=height)

# --- JSON ZU SVG KONVERTER FÜR DRUCKANSICHT ---
def json_zu_svg(json_str):
    try:
        import json, math
        data = json.loads(json_str)
        template = "Plain"
        shapes = []
        if isinstance(data, list):
            for s in data:
                if s.get("type") == "meta": template = s.get("template", "Plain")
                else: shapes.append(s)
        
        w, h = 550, 380
        svg = f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" style="border-radius: 4px; width: 100%; height: auto;">'
        
        # Fester Hintergrund und explizite Rechtecke statt Pattern (100% druckerfreundlich)
        svg += f'<rect width="100%" height="100%" fill="#2e7d32" />'
        for i in range(0, w, 50):
            if (i // 50) % 2 == 0:
                svg += f'<rect x="{i}" y="0" width="50" height="{h}" fill="#388e3c" />'
                
        svg += f'<rect x="30" y="30" width="{w-60}" height="{h-60}" fill="none" stroke="#ffffff" stroke-width="3" />'
        
        if template == "EinTor":
            svg += f'<rect x="100" y="200" width="350" height="150" fill="none" stroke="#ffffff" stroke-width="3" />'
            svg += f'<rect x="180" y="290" width="190" height="60" fill="none" stroke="#ffffff" stroke-width="3" />'
            svg += f'<rect x="215" y="350" width="120" height="16" fill="#e2e8f0" stroke="#ffffff" />'
            svg += f'<circle cx="275" cy="270" r="4" fill="#ffffff" />'
            svg += f'<path d="M 190 200 A 85 85 0 0 1 360 200" fill="none" stroke="#ffffff" stroke-width="3" />'
        elif template == "ZweiTore":
            svg += f'<line x1="30" y1="{h/2}" x2="{w-30}" y2="{h/2}" stroke="#ffffff" stroke-width="3" />'
            svg += f'<circle cx="275" cy="{h/2}" r="50" fill="none" stroke="#ffffff" stroke-width="3" />'
            svg += f'<circle cx="275" cy="{h/2}" r="4" fill="#ffffff" />'
            svg += f'<rect x="100" y="30" width="350" height="80" fill="none" stroke="#ffffff" stroke-width="3" />'
            svg += f'<rect x="180" y="30" width="190" height="30" fill="none" stroke="#ffffff" stroke-width="3" />'
            svg += f'<rect x="215" y="14" width="120" height="16" fill="#e2e8f0" stroke="#ffffff" />'
            svg += f'<circle cx="275" cy="90" r="4" fill="#ffffff" />'
            svg += f'<rect x="100" y="270" width="350" height="80" fill="none" stroke="#ffffff" stroke-width="3" />'
            svg += f'<rect x="180" y="320" width="190" height="30" fill="none" stroke="#ffffff" stroke-width="3" />'
            svg += f'<rect x="215" y="350" width="120" height="16" fill="#e2e8f0" stroke="#ffffff" />'
            svg += f'<circle cx="275" cy="290" r="4" fill="#ffffff" />'

        for s in shapes:
            t = s.get("type")
            c = esc(s.get("color", "#ffffff"))
            if t == "dot":
                x, y = s.get("x", 0), s.get("y", 0)
                svg += f'<circle cx="{x}" cy="{y}" r="11" fill="{c}" stroke="#ffffff" stroke-width="2" />'
                if s.get("label"):
                    for stil in ('fill="#ffffff" stroke="#ffffff" stroke-width="3"', 'fill="#000000"'):
                        svg += (f'<text x="{x+8}" y="{y+17}" font-family="Arial" font-weight="bold" font-size="11px" {stil}>'
                                f'{esc(s.get("label"))}</text>')
            elif t in ["line", "dashed"]:
                x1, y1, x2, y2 = s.get("x1", 0), s.get("y1", 0), s.get("x2", 0), s.get("y2", 0)
                dash = 'stroke-dasharray="8,6"' if t == "dashed" else ""
                svg += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="4" {dash} />'
                angle = math.atan2(y2 - y1, x2 - x1)
                svg += f'<polygon points="{x2},{y2} {x2 - 13 * math.cos(angle - math.pi/6)},{y2 - 13 * math.sin(angle - math.pi/6)} {x2 - 13 * math.cos(angle + math.pi/6)},{y2 - 13 * math.sin(angle + math.pi/6)}" fill="{c}" />'
            elif t == "curve":
                x0, y0, cx, cy, x2, y2 = s.get("x0", 0), s.get("y0", 0), s.get("cx", 0), s.get("cy", 0), s.get("x2", 0), s.get("y2", 0)
                svg += f'<path d="M {x0} {y0} Q {cx} {cy} {x2} {y2}" fill="none" stroke="{c}" stroke-width="4" />'
                angle = math.atan2(y2 - cy, x2 - cx)
                svg += f'<polygon points="{x2},{y2} {x2 - 13 * math.cos(angle - math.pi/6)},{y2 - 13 * math.sin(angle - math.pi/6)} {x2 - 13 * math.cos(angle + math.pi/6)},{y2 - 13 * math.sin(angle + math.pi/6)}" fill="{c}" />'
            elif t == "text":
                x, y = s.get("x", 0), s.get("y", 0)
                for i, l in enumerate(str(s.get("text", "")).split("\\n")):
                    svg += f'<text x="{x-10}" y="{y+10+(i*18)}" font-family="Arial" font-weight="bold" font-size="15px" fill="#000000">{esc(l)}</text>'
            elif t == "utensil":
                u, x, y = s.get("uType"), s.get("x", 0), s.get("y", 0)
                if u == "ball": svg += f'<circle cx="{x}" cy="{y}" r="6" fill="#ffffff" stroke="#000000" stroke-width="2" />'
                elif u == "cone": svg += f'<polygon points="{x},{y-10} {x+10},{y+10} {x-10},{y+10}" fill="#ea580c" />'
                elif u == "pole":
                    svg += f'<line x1="{x}" y1="{y-12}" x2="{x}" y2="{y+12}" stroke="#facc15" stroke-width="4" />'
                    svg += f'<circle cx="{x}" cy="{y+12}" r="4" fill="#000000" />'
                elif u == "minigoal": svg += f'<rect x="{x-20}" y="{y-5}" width="40" height="10" fill="none" stroke="#ffffff" stroke-width="4" />'
                elif u == "minigoal_v": svg += f'<rect x="{x-5}" y="{y-20}" width="10" height="40" fill="none" stroke="#ffffff" stroke-width="4" />'
                elif u == "largegoal": svg += f'<rect x="{x-45}" y="{y-10}" width="90" height="20" fill="none" stroke="#ffffff" stroke-width="5" />'
                elif u == "largegoal_v": svg += f'<rect x="{x-10}" y="{y-45}" width="20" height="90" fill="none" stroke="#ffffff" stroke-width="5" />'

        svg += '</svg>'
        return svg
    except Exception:
        return ""

# --- GENERATOR FÜR DRUCKFERTIGES DIN-A4 TRAININGSPLAN-PDF ---
def generiere_druck_html(einheits_titel, datum_str, phasen_liste):
    html_content = f"""
    <!DOCTYPE html>
    <html lang="de">
    <head>
        <meta charset="utf-8">
        <title>{esc(einheits_titel)}</title>
        <style>
            @page {{ size: A4 portrait; margin: 12mm; }}
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #0f172a; margin: 0; padding: 0; background-color: #fff; line-height: 1.3; font-size: 11pt; }}
            .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 3px solid #0284c7; padding-bottom: 8px; margin-bottom: 12px; }}
            .header h1 {{ margin: 0; font-size: 18pt; color: #0369a1; }}
            .header .meta {{ font-size: 9pt; color: #64748b; text-align: right; }}
            .phase-box {{ border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-bottom: 10px; page-break-inside: avoid; background-color: #f8fafc; }}
            .phase-title {{ font-size: 12pt; font-weight: bold; color: #0284c7; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; margin-bottom: 6px; }}
            .content-grid {{ display: flex; gap: 12px; }}
            .text-col {{ flex: 1.8; }}
            .gfx-col {{ flex: 1; max-width: 220px; text-align: center; display: flex; align-items: center; justify-content: center; }}
            .gfx-col svg {{ width: 100% !important; height: auto !important; max-height: 180px; border-radius: 4px; border: 1px solid #94a3b8; }}
            .section-label {{ font-weight: bold; color: #334155; font-size: 9.5pt; margin-top: 4px; display: block; }}
            .section-text {{ margin: 0 0 4px 0; font-size: 9pt; white-space: pre-line; color: #334155; }}
            .no-print {{ background: #e0f2fe; padding: 12px; text-align: center; font-weight: bold; margin-bottom: 15px; border-radius: 6px; border: 1px solid #bae6fd; }}
            .btn-print {{ background: #0284c7; color: white; border: none; padding: 8px 16px; font-size: 11pt; border-radius: 4px; cursor: pointer; margin-top: 6px; font-weight: bold; }}
            @media print {{ .no-print {{ display: none; }} body {{ background: white; }} .phase-box {{ border: 1px solid #94a3b8; }} }}
        </style>
    </head>
    <body>
        <div class="no-print">
            📄 Druckansicht bereit! Klicke auf den Button, um das PDF zu speichern:
            <br>
            <button class="btn-print" onclick="window.print()">🖨️ Als PDF speichern / Drucken</button>
        </div>
        
        <div class="header">
            <div>
                <h1>⚽ {esc(einheits_titel)}</h1>
                <span style="font-size: 10pt; color: #475569;">FC Alsterbrüder U13 – Trainingsplan</span>
            </div>
            <div class="meta">
                <b>Datum:</b> {datum_str}<br>
                <b>Feld:</b> Viertelfeld
            </div>
        </div>
    """

    for p in phasen_liste:
        svg_code = p.get('grafik', '').strip()
        if not svg_code or ('<svg' not in svg_code and not svg_code.startswith('[')):
            svg_code = p.get('svg_code', '').strip()
            
        if svg_code.startswith('['):
            svg_code = json_zu_svg(svg_code)
        svg_code = bereinige_svg(svg_code)
            
        # Texte intelligent zusammenführen
        text_content = p.get('aufbau', '').strip()
        if text_content and p.get('coaching', '').strip():
            text_content += "\n\n🗣️ COACHING-PUNKTE:\n" + p.get('coaching', '').strip()
        if not text_content:
            parts = []
            if p.get('setup_text'): parts.append(f"🛠️ Aufbau: {p.get('setup_text')}")
            if p.get('flow_text'): parts.append(f"🏃‍♂️ Ablauf: {p.get('flow_text')}")
            if p.get('coaching_points'): parts.append(f"🗣️ Coaching: {p.get('coaching_points')}")
            text_content = "\n\n".join(parts) if parts else "-"

        html_content += f"""
        <div class="phase-box">
            <div class="phase-title">{esc(p.get('phase', p.get('phase_title', 'Phase')))}: {esc(p.get('name', p.get('exercise_name', 'Übung')))}</div>
            <div class="content-grid">
                <div class="text-col">
                    <span class="section-label">🛠️ Beschreibung & Coaching:</span>
                    <p class="section-text">{esc(text_content)}</p>
                </div>
                <div class="gfx-col">
                    {svg_code if ("<svg" in svg_code) else "<span style='font-size: 8pt; color: #94a3b8;'>Keine Skizze</span>"}
                </div>
            </div>
        </div>
        """

    html_content += """
    </body>
    </html>
    """
    return html_content

import sqlite3
# Datenbank und Backups liegen immer im Ordner von tracker.py, egal aus welchem Ordner die App gestartet wird.
# Ausnahme: Gibt es dort noch keine Datenbank, aber im Startordner, wird die vorhandene weiter benutzt (kein leerer Neustart).
APP_ORDNER = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(APP_ORDNER, "alsterbrueder_daten.db")
if not os.path.exists(DB_FILE) and os.path.exists("alsterbrueder_daten.db"):
    DB_FILE = os.path.abspath("alsterbrueder_daten.db")
BACKUP_ORDNER = os.path.join(os.path.dirname(DB_FILE), "backups")

# --- SQLITE SETUP (KUGELSICHERER SPEICHER) ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Wir erstellen eine Tabelle mit einem einzigen Key-Value Paar ("main", "JSON-DATEN")
    c.execute('CREATE TABLE IF NOT EXISTS store (id TEXT PRIMARY KEY, data TEXT)')
    conn.commit()
    conn.close()

init_db()

POSITIONS = [
    "TW", "IV", "LIV", "RIV", "RV", "LV", 
    "LZDM", "RZDM", "ZDM", "LZM", "RZM", "ZM", "LZOM", "RZOM", "ZOM", "LM", "RM", 
    "LS", "RS", "MS", "LF", "RF"
]

# --- STANDARDISIERTE 5 TRAININGS-PHASEN ---
PHASEN_NAMEN = [
    "Phase 1: Aufwärmen",
    "Phase 2: Passspiel",
    "Phase 3: Rondo",
    "Phase 4: Duelle / Druck",
    "Phase 5: Abschlussspiel"
]

# --- SICHERE HOLUNG DER SENSIBLEN DATEN (SECRETS) ---
def get_secret_value(key_name, default_val=""):
    try:
        if key_name in st.secrets:
            return str(st.secrets[key_name]).strip()
    except Exception:
        pass
    return default_val

API_URL = get_secret_value("API_URL", "")
GEMINI_API_KEY = get_secret_value("GEMINI_API_KEY", "")

def get_background_gemini_key():
    return get_secret_value("GEMINI_API_KEY", GEMINI_API_KEY)

# --- HILFSFUNKTIONEN ---
def sind_verwandt(pos1, pos2):
    # Exakte Positions-Familien nach Coach-Vorgabe:
    # 1. Reine DM-Familie (kein OM!)
    dm_familie = {"ZDM", "RZDM", "LZDM", "ZM", "RZM", "LZM"}
    # 2. Reine OM-Familie (kein DM!)
    om_familie = {"ZOM", "RZOM", "LZOM", "ZM", "RZM", "LZM"}
    # 3. ZM-Allrounder (kann das gesamte Zentrum bedienen)
    zm_familie = {"ZM", "ZOM", "RZOM", "LZOM", "RZM", "LZM", "ZDM", "RZDM", "LZDM"}
    
    # 4. Abwehr- & Außenbahn-Familien
    iv_familie = {"IV", "LIV", "RIV"}
    av_familie = {"RV", "LV"}
    fluegel_familie = {"LF", "RF", "RM", "LM"}
    sturm_familie = {"MS", "RS", "LS"}

    # Prüfen, wer mit wem verwandt ist:
    if pos1 in dm_familie and pos2 in dm_familie:
        # Verhindert strikt, dass ein ZDM als ZOM/LZOM/RZOM aufgestellt wird
        if "ZDM" in pos1 and ("ZOM" in pos2): return False
        return True
        
    if pos1 in om_familie and pos2 in om_familie:
        # Verhindert strikt, dass ein ZOM als ZDM/LZDM/RZDM aufgestellt wird
        if "ZOM" in pos1 and ("ZDM" in pos2): return False
        return True

    if pos1 in zm_familie and pos2 in zm_familie:
        # Wenn die primäre Position ZM/RZM/LZM ist, geht das gesamte Zentrum
        if pos1 in {"ZM", "RZM", "LZM"}: return True

    for fam in [iv_familie, av_familie, fluegel_familie, sturm_familie]:
        if pos1 in fam and pos2 in fam:
            return True
            
    return False

def kurzes_namensformat(vollname, alle_namen_liste):
    teile = vollname.strip().split()
    if not teile:
        return ""
    vorname = teile[0]
    nachname = teile[1] if len(teile) > 1 else ""

    # Prüfen, ob der Vorname mehrmals im Kader vorkommt
    vornamen_anzahl = sum(1 for n in alle_namen_liste if n.strip().split()[0].lower() == vorname.lower())

    if vornamen_anzahl > 1 and nachname:
        return f"{vorname} {nachname[0]}."
    return vorname

# Level nach EP (von Pascal am 26.12.2026 festgelegt). Die Namen steigen nur auf, kein Level klingt nach Abwertung.
LEVEL_STUFEN = [(0, "🟢 Talent"), (75, "🔵 Perspektivspieler"), (175, "🟣 Rotationsspieler"),
                (300, "🟠 Stammspieler"), (450, "🔴 Schlüsselspieler"), (650, "👑 Alsterbrüder-Legende")]

def berechne_level(punkte):
    level = LEVEL_STUFEN[0][1]
    for schwelle, name in LEVEL_STUFEN:
        if punkte >= schwelle:
            level = name
    return level

# --- NATIVE HTML5 TAKTIKBOARD KOMPONENTE (PERFEKTE GEOMETRIE & MAGNETE) ---
def render_html5_taktikboard():
    html_code = r"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; padding: 0; background: #f8fafc; }
        .toolbar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; align-items: center; background: #ffffff; padding: 8px 12px; border-radius: 8px; border: 1px solid #cbd5e1; }
        .toolbar-label { font-size: 13px; font-weight: bold; color: #334155; margin-right: 4px; }
        .drag-item { display: inline-flex; align-items: center; justify-content: center; width: 34px; height: 34px; background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 6px; cursor: grab; font-size: 18px; user-select: none; transition: all 0.15s ease; touch-action: manipulation; }
        .drag-item:active, .drag-item.selected-item { cursor: grabbing; transform: scale(1.15); background: #3b82f6; border-color: #1d4ed8; box-shadow: 0 0 8px rgba(59, 130, 246, 0.6); }
        .tool-btn { padding: 6px 12px; border-radius: 6px; border: 1px solid #94a3b8; font-size: 13px; cursor: pointer; background: #fff; color: #334155; }
        .tool-btn.active { background: #e2e8f0; border-color: #475569; font-weight: bold; box-shadow: inset 0 2px 4px rgba(0,0,0,0.1); }
        .btn-action { border: none; font-weight: bold; color: white; padding: 6px 10px; border-radius: 6px; cursor: pointer; font-size: 13px; }
        .btn-success { background: #16a34a; }
        .btn-danger { background: #ef4444; }
        .divider { border-left: 2px solid #e2e8f0; height: 24px; margin: 0 4px; }
        .status-bar { font-size: 12.5px; font-weight: bold; color: #1e3a8a; background: #f0fdf4; padding: 7px 12px; border-radius: 6px; margin-bottom: 8px; border: 1px solid #bbf7d0; }
        #board-container { position: relative; width: 100%; max-width: 550px; aspect-ratio: 550 / 380; height: auto; box-shadow: 0 4px 12px rgba(0,0,0,0.15); border-radius: 8px; overflow: hidden; touch-action: none; }
        canvas { position: absolute; top: 0; left: 0; width: 100%; height: 100%; cursor: crosshair; touch-action: none; -webkit-user-select: none; user-select: none; }
        /* Handy: kompaktere Werkzeugleisten, Spielfeld passt sich der Bildschirmbreite an */
        @media (max-width: 600px) {
            .toolbar { gap: 5px; padding: 6px 8px; }
            .toolbar-label { width: 100%; font-size: 12px; }
            .drag-item { width: 30px; height: 30px; font-size: 16px; }
            .tool-btn, .btn-action { padding: 5px 8px; font-size: 12px; }
            .divider { display: none; }
            #templateSelect { margin-left: 0 !important; }
            .status-bar { font-size: 11.5px; }
        }
        
        #textModal { display:none; position:absolute; z-index:100; left:50%; top:50%; transform:translate(-50%, -50%); background:white; padding:15px; border-radius:8px; box-shadow:0 4px 15px rgba(0,0,0,0.3); border:1px solid #cbd5e1; width:240px; }
        #textModalInput { width:100%; box-sizing:border-box; padding:6px; border-radius:4px; border:1px solid #94a3b8; font-family:sans-serif; resize:none; }
    </style>
    </head>
    <body>

    <div class="toolbar">
        <div class="toolbar-label">Symbole:</div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'dot', '#facc15')" onclick="selectItemMobile(this, 'dot', '#facc15')" title="Spieler Gelb">🟡</div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'dot', '#ef4444')" onclick="selectItemMobile(this, 'dot', '#ef4444')" title="Spieler Rot">🔴</div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'dot', '#000000')" onclick="selectItemMobile(this, 'dot', '#000000')" title="Torwart">⚫</div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'utensil', 'ball', '#ffffff')" onclick="selectItemMobile(this, 'utensil', 'ball', '#ffffff')" title="Ball">⚽</div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'utensil', 'cone', '#ea580c')" onclick="selectItemMobile(this, 'utensil', 'cone', '#ea580c')" title="Hütchen">🔺</div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'utensil', 'pole', '#facc15')" onclick="selectItemMobile(this, 'utensil', 'pole', '#facc15')" title="Stange">📍</div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'utensil', 'minigoal', '#ffffff')" onclick="selectItemMobile(this, 'utensil', 'minigoal', '#ffffff')" title="Minitor (H)">🥅</div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'utensil', 'minigoal_v', '#ffffff')" onclick="selectItemMobile(this, 'utensil', 'minigoal_v', '#ffffff')" title="Minitor (V)">🥅<sup style="font-size:10px">V</sup></div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'utensil', 'largegoal', '#ffffff')" onclick="selectItemMobile(this, 'utensil', 'largegoal', '#ffffff')" title="Großes Tor (H)">🥅<sub style="font-size:10px">LH</sub></div>
        <div class="drag-item" draggable="true" ondragstart="onDragStart(event, 'utensil', 'largegoal_v', '#ffffff')" onclick="selectItemMobile(this, 'utensil', 'largegoal_v', '#ffffff')" title="Großes Tor (V)">🥅<sub style="font-size:10px">LV</sub></div>
        <button class="tool-btn" style="margin-left:auto;" onclick="addTextShape()">🔤 Text</button>
    </div>

    <div class="toolbar">
        <div class="toolbar-label">Tools:</div>
        <button id="btn_move" class="tool-btn active" onclick="setTool('move')" title="Objekte verschieben">✋ Bewegen</button>
        <button id="btn_multiselect" class="tool-btn" onclick="setTool('multiselect')" title="Auf dem Handy: Tippe mehrere Symbole nacheinander an">☑️ Mehrfach</button>
        <button id="btn_line" class="tool-btn" onclick="setTool('line')">📏 Pass</button>
        <button id="btn_dashed" class="tool-btn" onclick="setTool('dashed')">🏁 Lauf</button>
        <button id="btn_curve" class="tool-btn" onclick="setTool('curve')">➰ Kurve</button>
        
        <div class="divider"></div>
        <button class="tool-btn" onclick="undoLast()" title="Aktion rückgängig machen">↩️ Zurück</button>
        <button class="tool-btn" onclick="redoLast()" title="Aktion wiederholen">↪️ Vor</button>
        <div class="divider"></div>
        <button class="tool-btn" onclick="copySelection()" title="Auswahl kopieren (Strg+C)">📋 Kopieren</button>
        <button class="tool-btn" onclick="pasteSelection()" title="Auswahl einfügen (Strg+V)">📥 Einfügen</button>
        <button class="tool-btn" style="color: #ef4444;" onclick="deleteSelection()" title="Auswahl löschen (Entf)">🗑️ Löschen</button>
        
        <div class="divider"></div>
        <button class="tool-btn" onclick="exportShapes()" title="Bauplan für später speichern">💾 Export</button>
        <button class="tool-btn" onclick="importShapes()" title="Bauplan wieder laden">📂 Import</button>
        <button class="tool-btn" style="background:#0284c7; color:white; font-weight:bold;" onclick="sendToExercise()" title="Skizze direkt an eine Übung anhängen">⚽ An Übung senden</button>
        
        <div class="divider"></div>
        <select id="templateSelect" style="margin-left:auto; padding:5px; border-radius:6px; border:1px solid #94a3b8;" onchange="resetPitch()">
            <option value="Plain">🟩 Leeres Feld</option>
            <option value="EinTor">🥅 1 Tor & 16er</option>
            <option value="ZweiTore">🥅🥅 2 Tore</option>
        </select>
        <button class="btn-action btn-danger" onclick="clearDrawings()" title="Alles löschen">💥</button>
        <button class="btn-action btn-success" onclick="downloadSketch()" title="Bild als PNG speichern">📸</button>
    </div>

    <div id="statusBar" class="status-bar">💡 Aktiviere "Markieren" und ziehe einen Rahmen über den Rasen, um mehrere Objekte zu wählen!</div>

    <div id="board-container">
        <canvas id="pitchCanvas" width="550" height="380"></canvas>
        <canvas id="drawCanvas" width="550" height="380"></canvas>
        
        <!-- Text-Eingabefenster -->
        <div id="textModal">
            <div style="margin-bottom:8px; font-weight:bold; font-size:13px; color:#334155;">📝 Text eingeben:</div>
            <textarea id="textModalInput" rows="3" placeholder="Dein Text hier..."></textarea>
            <div style="font-size:10px; color:#64748b; margin-top:4px;">[Enter] Speichern | [Strg+Enter] Absatz</div>
            <div style="margin-top:10px; display:flex; justify-content:flex-end; gap:8px;">
                <button onclick="closeTextModal(false)" style="padding:6px 12px; cursor:pointer; background:#f1f5f9; border:1px solid #cbd5e1; border-radius:4px; font-size:12px;">Abbrechen</button>
                <button onclick="closeTextModal(true)" style="padding:6px 12px; cursor:pointer; background:#1e3a8a; color:white; border:none; border-radius:4px; font-weight:bold; font-size:12px;">Speichern</button>
            </div>
        </div>
    </div>

    <script>
        const pitchCanvas = document.getElementById('pitchCanvas');
        const pitchCtx = pitchCanvas.getContext('2d');
        const drawCanvas = document.getElementById('drawCanvas');
        const drawCtx = drawCanvas.getContext('2d');
        const statusBar = document.getElementById('statusBar');

        let shapes = []; 
        let history = []; 
        let redoHistory = [];
        let curveStep = 0;
        let curveP0 = {x: 0, y: 0};
        let curveP2 = {x: 0, y: 0};
        
        let selectedShapes = [];
        let clipboard = [];
        let isSelecting = false;
        let selStart = {x: 0, y: 0};
        let selEnd = {x: 0, y: 0};
        
        let isDragging = false;
        let dragTarget = null; 
        let isLineDrawing = false;
        let lineStart = {x: 0, y: 0};
        let activeTool = 'move';
        
        // Touch/Mobile Platzierungs-Variable
        let selectedMobileItem = null;

        function selectItemMobile(element, type, subtypeOrColor, overrideColor = null) {
            document.querySelectorAll('.drag-item').forEach(el => el.classList.remove('selected-item'));
            
            if (selectedMobileItem && selectedMobileItem.element === element) {
                selectedMobileItem = null;
                updateStatus();
                return;
            }
            
            element.classList.add('selected-item');
            selectedMobileItem = { element: element, type: type, subtypeOrColor: subtypeOrColor, overrideColor: overrideColor };
            statusBar.innerText = "👉 Tippe jetzt auf das Spielfeld, um das Symbol zu platzieren!";
        }

        function setTool(t) {
            selectedMobileItem = null;
            document.querySelectorAll('.drag-item').forEach(el => el.classList.remove('selected-item'));
            activeTool = t;
            document.querySelectorAll('.tool-btn').forEach(b => b.classList.remove('active'));
            document.getElementById('btn_' + t).classList.add('active');
            curveStep = 0;
            updateStatus();
            redrawAll();
        }

        function updateStatus() {
            if (activeTool === 'curve') {
                if (curveStep === 0) statusBar.innerText = "🎯 Flugkurve: 1. Klick = STARTPUNKT setzen.";
                else if (curveStep === 1) statusBar.innerText = "🎯 Flugkurve: 2. Klick = ZIELPUNKT setzen.";
                else if (curveStep === 2) statusBar.innerText = "🎯 Flugkurve: Bewege Maus für Bogen & klicke zum FIXIEREN!";
            } else if (activeTool === 'line' || activeTool === 'dashed') {
                statusBar.innerText = "📏 Pass/Laufweg: Klicke auf den freien Rasen & ziehe die Maus.";
            } else {
                statusBar.innerText = "💡 Ziehe einen Rahmen über den Rasen, um mehrere Symbole zu markieren!";
            }
        }

        function exportShapes() {
            if (shapes.length === 0) {
                alert("Es gibt nichts zu exportieren! Das Feld ist leer.");
                return;
            }
            const currentTemplate = document.getElementById('templateSelect').value;
            const exportData = [...shapes, { type: 'meta', template: currentTemplate }];
            const dataStr = JSON.stringify(exportData);
            
            navigator.clipboard.writeText(dataStr).then(() => {
                alert("✅ Code erfolgreich kopiert! Du kannst ihn jetzt mit Strg+V einfügen.");
                statusBar.innerText = "✅ Taktik-Code in Zwischenablage kopiert!";
            }).catch(err => {
                // Fallback, falls der Browser den direkten Zugriff blockiert
                prompt("Dein Browser blockiert das automatische Kopieren. Kopiere den Code hier (Strg+C):", dataStr);
            });
        }

        function importShapes() {
            const dataStr = prompt("Füge hier deinen Taktik-Code ein (Strg+V):");
            if (dataStr) {
                try {
                    const parsed = JSON.parse(dataStr);
                    if (Array.isArray(parsed)) {
                        saveSnapshot();
                        
                        const metaObj = parsed.find(s => s.type === 'meta');
                        if (metaObj && metaObj.template) {
                            document.getElementById('templateSelect').value = metaObj.template;
                            resetPitch();
                        }
                        
                        shapes = parsed.filter(s => s.type !== 'meta');
                        selectedShapes = [];
                        redrawAll();
                        statusBar.innerText = "📂 Skizze erfolgreich geladen und kann jetzt bearbeitet werden!";
                    } else {
                        alert("Das sieht nicht nach einem gültigen Taktik-Code aus.");
                    }
                } catch(e) {
                    alert("Ungültiger Code! Fehler beim Einlesen.");
                }
            }
        }

        function sendToExercise() {
            if (shapes.length === 0) {
                alert("Das Feld ist leer! Zeichne zuerst eine Skizze.");
                return;
            }
            const currentTemplate = document.getElementById('templateSelect').value;
            const exportData = [...shapes, { type: 'meta', template: currentTemplate }];
            const dataStr = JSON.stringify(exportData);
            
            navigator.clipboard.writeText(dataStr).then(() => {
                alert("⚽ Code kopiert! Scrolle jetzt nach unten und füge ihn bei der Übung ein.");
                statusBar.innerText = "⚽ Taktik-Code in die Zwischenablage kopiert!";
            }).catch(err => {
                prompt("📋 Kopiere diesen Taktik-Code (Strg+C) und füge ihn unten im Zuordnungs-Formular ein:", dataStr);
            });
        }

        function onDragStart(e, type, subtypeOrColor, overrideColor = null) {
            const data = { type: type };
            if (type === 'dot') data.color = subtypeOrColor;
            else if (type === 'utensil') {
                data.uType = subtypeOrColor;
                data.color = overrideColor;
            }
            e.dataTransfer.setData('text/plain', JSON.stringify(data));
            e.dataTransfer.effectAllowed = 'copy';
        }

        drawCanvas.addEventListener('dragover', (e) => {
            e.preventDefault();
            e.dataTransfer.dropEffect = 'copy';
        });

        drawCanvas.addEventListener('drop', (e) => {
            e.preventDefault();
            const pos = getPos(e);
            try {
                const data = JSON.parse(e.dataTransfer.getData('text/plain'));
                saveSnapshot();
                let newShape;
                if (data.type === 'dot') {
                    newShape = { type: 'dot', x: pos.x, y: pos.y, color: data.color };
                    shapes.push(newShape);
                } else if (data.type === 'utensil') {
                    newShape = { type: 'utensil', uType: data.uType, x: pos.x, y: pos.y, color: data.color || '#ffffff' };
                    shapes.push(newShape);
                }
                if (newShape) selectedShapes = [newShape];
                setTool('move');
                redrawAll();
            } catch (err) {}
        });

        const textModal = document.getElementById('textModal');
        const textModalInput = document.getElementById('textModalInput');
        let pendingTextPos = null;

        function addTextShape() {
            pendingTextPos = { x: 275, y: 190 };
            textModal.style.display = 'block';
            textModalInput.value = '';
            textModalInput.focus();
            statusBar.innerText = "🔤 Gib deinen Text ein.";
        }

        function closeTextModal(save) {
            textModal.style.display = 'none';
            if (save) {
                const txt = textModalInput.value.trim();
                if (txt && pendingTextPos) {
                    saveSnapshot();
                    let newShape = { type: 'text', text: txt, x: pendingTextPos.x, y: pendingTextPos.y, color: '#000000' };
                    shapes.push(newShape);
                    selectedShapes = [newShape]; 
                    setTool('move');
                    redrawAll();
                    statusBar.innerText = "🔤 Text platziert. Du kannst ihn jetzt verschieben.";
                }
            } else {
                updateStatus();
            }
            pendingTextPos = null;
        }

        textModalInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && e.ctrlKey) {
                e.preventDefault();
                const cursorPos = this.selectionStart;
                const textBefore = this.value.substring(0, cursorPos);
                const textAfter = this.value.substring(this.selectionEnd, this.value.length);
                this.value = textBefore + '\\n' + textAfter;
                this.selectionStart = this.selectionEnd = cursorPos + 1;
            } else if (e.key === 'Enter' && !e.ctrlKey) {
                e.preventDefault();
                closeTextModal(true);
            }
        });

        function deleteSelection() {
            if (selectedShapes.length > 0) {
                saveSnapshot();
                shapes = shapes.filter(s => !selectedShapes.includes(s));
                selectedShapes = [];
                redrawAll();
                statusBar.innerText = "🗑️ Auswahl gelöscht.";
            }
        }

        function copySelection() {
            if (selectedShapes.length > 0) {
                clipboard = JSON.parse(JSON.stringify(selectedShapes));
                statusBar.innerText = `📋 ${clipboard.length} Objekt(e) kopiert!`;
            }
        }

        function pasteSelection() {
            if (clipboard.length > 0) {
                saveSnapshot();
                selectedShapes = [];
                const newShapes = JSON.parse(JSON.stringify(clipboard));
                newShapes.forEach(s => {
                    const offset = 20;
                    if (s.x !== undefined) { s.x += offset; s.y += offset; }
                    if (s.x1 !== undefined) { s.x1 += offset; s.y1 += offset; s.x2 += offset; s.y2 += offset; }
                    if (s.x0 !== undefined) { s.x0 += offset; s.y0 += offset; s.cx += offset; s.cy += offset; s.x2 += offset; s.y2 += offset; }
                    shapes.push(s);
                    selectedShapes.push(s);
                });
                clipboard = JSON.parse(JSON.stringify(newShapes)); 
                setTool('move');
                redrawAll();
                statusBar.innerText = "📥 Objekte eingefügt!";
            }
        }

        window.addEventListener('keydown', function(e) {
            if (document.activeElement.tagName === 'TEXTAREA' || document.activeElement.tagName === 'INPUT') return;
            
            const key = e.key.toLowerCase();
            
            if (e.key === 'Escape') {
                // Esc: Werkzeug/Symbol abwählen und Markierung aufheben -> zurück zu "Bewegen"
                e.preventDefault();
                selectedShapes = [];
                setTool('move');
                statusBar.innerText = "⎋ Auswahl aufgehoben – du kannst jetzt einen Bereich markieren.";
            } else if (e.key === 'Delete' || e.key === 'Backspace') {
                deleteSelection();
            } else if (key === 'c' && (e.ctrlKey || e.metaKey)) {
                copySelection();
            } else if (key === 'v' && (e.ctrlKey || e.metaKey)) {
                pasteSelection();
            } else if (key === 'z' && (e.ctrlKey || e.metaKey) && e.shiftKey) {
                e.preventDefault();
                redoLast();
            } else if (key === 'z' && (e.ctrlKey || e.metaKey) && !e.shiftKey) {
                e.preventDefault();
                undoLast();
            } else if (key === 'y' && (e.ctrlKey || e.metaKey)) {
                e.preventDefault();
                redoLast();
            }
        });

        function drawPitch() {
            const type = document.getElementById('templateSelect').value;
            const w = 550, h = 380;
            
            pitchCtx.fillStyle = "#2e7d32";
            pitchCtx.fillRect(0, 0, w, h);
            
            pitchCtx.fillStyle = "#388e3c";
            for(let i=0; i<w; i+=50) {
                if((i/50)%2 === 0) pitchCtx.fillRect(i, 0, 50, h);
            }

            pitchCtx.strokeStyle = "#ffffff";
            pitchCtx.lineWidth = 3;

            if(type === "EinTor") {
                const goalLineY = 350;
                const penaltyBoxTopY = 200;
                const penaltySpotY = 270;
                const centerX = 275;

                pitchCtx.strokeRect(30, 30, w-60, h-60);
                pitchCtx.strokeRect(100, penaltyBoxTopY, 350, 150);
                pitchCtx.strokeRect(180, 290, 190, 60);
                
                pitchCtx.fillStyle = "#e2e8f0";
                pitchCtx.fillRect(215, goalLineY, 120, 16);
                pitchCtx.strokeRect(215, goalLineY, 120, 16);
                
                pitchCtx.fillStyle = "#ffffff";
                pitchCtx.beginPath(); pitchCtx.arc(centerX, penaltySpotY, 4, 0, Math.PI*2); pitchCtx.fill();
                
                const arcRadius = 85;
                const yDist = penaltySpotY - penaltyBoxTopY; 
                const intersectAngle = Math.asin(yDist / arcRadius);
                
                pitchCtx.beginPath();
                pitchCtx.arc(centerX, penaltySpotY, arcRadius, Math.PI + intersectAngle, Math.PI * 2 - intersectAngle);
                pitchCtx.stroke();
                
            } else if (type === "ZweiTore") {
                const centerX = 275;
                pitchCtx.strokeRect(30, 30, w-60, h-60);
                pitchCtx.beginPath(); pitchCtx.moveTo(30, h/2); pitchCtx.lineTo(w-30, h/2); pitchCtx.stroke();
                pitchCtx.beginPath(); pitchCtx.arc(centerX, h/2, 50, 0, Math.PI*2); pitchCtx.stroke();
                pitchCtx.fillStyle = "#ffffff";
                pitchCtx.beginPath(); pitchCtx.arc(centerX, h/2, 4, 0, Math.PI*2); pitchCtx.fill();
                
                pitchCtx.strokeRect(100, 270, 350, 80);
                pitchCtx.strokeRect(180, 320, 190, 30);
                pitchCtx.fillStyle = "#e2e8f0"; pitchCtx.fillRect(215, 350, 120, 16); pitchCtx.strokeRect(215, 350, 120, 16);
                pitchCtx.fillStyle = "#ffffff"; pitchCtx.beginPath(); pitchCtx.arc(centerX, 290, 4, 0, Math.PI*2); pitchCtx.fill();
                
                pitchCtx.strokeRect(100, 30, 350, 80);
                pitchCtx.strokeRect(180, 30, 190, 30);
                pitchCtx.fillStyle = "#e2e8f0"; pitchCtx.fillRect(215, 14, 120, 16); pitchCtx.strokeRect(215, 14, 120, 16);
                pitchCtx.fillStyle = "#ffffff"; pitchCtx.beginPath(); pitchCtx.arc(centerX, 90, 4, 0, Math.PI*2); pitchCtx.fill();
            } else {
                pitchCtx.strokeRect(30, 30, w-60, h-60);
            }
        }

        function resetPitch() { drawPitch(); curveStep = 0; updateStatus(); }

        function drawArrowHead(ctx, fromX, fromY, toX, toY, color) {
            const headlen = 13; const dx = toX - fromX; const dy = toY - fromY; const angle = Math.atan2(dy, dx);
            ctx.fillStyle = color; ctx.beginPath();
            ctx.moveTo(toX, toY);
            ctx.lineTo(toX - headlen * Math.cos(angle - Math.PI / 6), toY - headlen * Math.sin(angle - Math.PI / 6));
            ctx.lineTo(toX - headlen * Math.cos(angle + Math.PI / 6), toY - headlen * Math.sin(angle + Math.PI / 6));
            ctx.closePath(); ctx.fill();
        }

        function redrawAll() {
            drawCtx.clearRect(0, 0, 550, 380);

            shapes.forEach(s => {
                drawCtx.strokeStyle = s.color;
                drawCtx.fillStyle = s.color;

                if (s.type === 'dot') {
                    drawCtx.beginPath(); drawCtx.arc(s.x, s.y, 11, 0, Math.PI * 2); drawCtx.fill();
                    drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 2; drawCtx.stroke();
                    if (s.label) {
                        drawCtx.font = "bold 11px Arial"; drawCtx.lineWidth = 3; drawCtx.strokeStyle = "#ffffff";
                        drawCtx.strokeText(s.label, s.x + 8, s.y + 17); drawCtx.fillStyle = "#000000"; drawCtx.fillText(s.label, s.x + 8, s.y + 17);
                    }
                } else if (s.type === 'line' || s.type === 'dashed') {
                    drawCtx.lineWidth = 4; drawCtx.setLineDash(s.type === 'dashed' ? [8, 6] : []);
                    drawCtx.beginPath(); drawCtx.moveTo(s.x1, s.y1); drawCtx.lineTo(s.x2, s.y2); drawCtx.stroke();
                    drawCtx.setLineDash([]); drawArrowHead(drawCtx, s.x1, s.y1, s.x2, s.y2, s.color);
                } else if (s.type === 'curve') {
                    drawCtx.lineWidth = 4; drawCtx.beginPath(); drawCtx.moveTo(s.x0, s.y0);
                    drawCtx.quadraticCurveTo(s.cx, s.cy, s.x2, s.y2); drawCtx.stroke();
                    drawArrowHead(drawCtx, s.cx, s.cy, s.x2, s.y2, s.color);
                } else if (s.type === 'text') {
                    drawCtx.font = "bold 15px Arial";
                    drawCtx.shadowColor = "rgba(255,255,255,0.7)"; drawCtx.shadowBlur = 4;
                    const lines = s.text.split('\\n');
                    for (let i = 0; i < lines.length; i++) {
                        drawCtx.fillText(lines[i], s.x - 10, s.y + 5 + (i * 18));
                    }
                    drawCtx.shadowBlur = 0;
                } else if (s.type === 'utensil') {
                    if (s.uType === 'ball') {
                        drawCtx.fillStyle = "#ffffff"; drawCtx.beginPath(); drawCtx.arc(s.x, s.y, 6, 0, Math.PI * 2); drawCtx.fill();
                        drawCtx.strokeStyle = "#000000"; drawCtx.lineWidth = 2; drawCtx.stroke();
                    } else if (s.uType === 'cone') {
                        drawCtx.fillStyle = "#ea580c"; drawCtx.beginPath();
                        drawCtx.moveTo(s.x, s.y - 10); drawCtx.lineTo(s.x + 10, s.y + 10); drawCtx.lineTo(s.x - 10, s.y + 10); drawCtx.fill();
                    } else if (s.uType === 'pole') {
                        drawCtx.strokeStyle = "#facc15"; drawCtx.lineWidth = 4;
                        drawCtx.beginPath(); drawCtx.moveTo(s.x, s.y + 12); drawCtx.lineTo(s.x, s.y - 12); drawCtx.stroke();
                        drawCtx.fillStyle = "#000"; drawCtx.beginPath(); drawCtx.arc(s.x, s.y + 12, 4, 0, Math.PI*2); drawCtx.fill();
                    } else if (s.uType === 'minigoal') {
                        drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 4; 
                        drawCtx.strokeRect(s.x - 20, s.y - 5, 40, 10);
                        drawCtx.strokeStyle = "rgba(255,255,255,0.4)"; drawCtx.lineWidth = 1; drawCtx.beginPath();
                        for(let i=-15; i<=15; i+=5) { drawCtx.moveTo(s.x + i, s.y - 5); drawCtx.lineTo(s.x + i, s.y + 5); }
                        drawCtx.stroke();
                    } else if (s.uType === 'minigoal_v') {
                        drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 4; 
                        drawCtx.strokeRect(s.x - 5, s.y - 20, 10, 40);
                        drawCtx.strokeStyle = "rgba(255,255,255,0.4)"; drawCtx.lineWidth = 1; drawCtx.beginPath();
                        for(let i=-15; i<=15; i+=5) { drawCtx.moveTo(s.x - 5, s.y + i); drawCtx.lineTo(s.x + 5, s.y + i); }
                        drawCtx.stroke();
                    } else if (s.uType === 'largegoal') {
                        drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 5; 
                        drawCtx.strokeRect(s.x - 45, s.y - 10, 90, 20);
                        drawCtx.strokeStyle = "rgba(255,255,255,0.4)"; drawCtx.lineWidth = 1.5; drawCtx.beginPath();
                        for(let i=-40; i<=40; i+=8) { drawCtx.moveTo(s.x + i, s.y - 10); drawCtx.lineTo(s.x + i, s.y + 10); }
                        for(let j=-5; j<=5; j+=5) { drawCtx.moveTo(s.x - 45, s.y + j); drawCtx.lineTo(s.x + 45, s.y + j); }
                        drawCtx.stroke();
                    } else if (s.uType === 'largegoal_v') {
                        drawCtx.strokeStyle = "#ffffff"; drawCtx.lineWidth = 5; 
                        drawCtx.strokeRect(s.x - 10, s.y - 45, 20, 90);
                        drawCtx.strokeStyle = "rgba(255,255,255,0.4)"; drawCtx.lineWidth = 1.5; drawCtx.beginPath();
                        for(let i=-40; i<=40; i+=8) { drawCtx.moveTo(s.x - 10, s.y + i); drawCtx.lineTo(s.x + 10, s.y + i); }
                        for(let j=-5; j<=5; j+=5) { drawCtx.moveTo(s.x + j, s.y - 45); drawCtx.lineTo(s.x + j, s.y + 45); }
                        drawCtx.stroke();
                    }
                }
            });

            // Highlights
            selectedShapes.forEach(s => {
                drawCtx.strokeStyle = "#3b82f6"; 
                drawCtx.lineWidth = 2;
                drawCtx.setLineDash([4, 4]);
                
                if (s.type === 'dot' || s.type === 'text' || s.type === 'utensil') {
                    drawCtx.beginPath(); drawCtx.arc(s.x, s.y, 22, 0, Math.PI * 2); drawCtx.stroke();
                } else if (s.type === 'line' || s.type === 'dashed') {
                    drawCtx.beginPath(); drawCtx.arc(s.x1, s.y1, 10, 0, Math.PI * 2); drawCtx.stroke();
                    drawCtx.beginPath(); drawCtx.arc(s.x2, s.y2, 10, 0, Math.PI * 2); drawCtx.stroke();
                    let midX = (s.x1 + s.x2) / 2; let midY = (s.y1 + s.y2) / 2;
                    drawCtx.beginPath(); drawCtx.arc(midX, midY, 14, 0, Math.PI * 2); drawCtx.stroke();
                } else if (s.type === 'curve') {
                    drawCtx.beginPath(); drawCtx.arc(s.x0, s.y0, 10, 0, Math.PI * 2); drawCtx.stroke();
                    drawCtx.beginPath(); drawCtx.arc(s.x2, s.y2, 10, 0, Math.PI * 2); drawCtx.stroke();
                    let midX = (s.x0 + s.x2) / 2; let midY = (s.y0 + s.y2) / 2;
                    drawCtx.beginPath(); drawCtx.arc(midX, midY, 14, 0, Math.PI * 2); drawCtx.stroke();
                }
                drawCtx.setLineDash([]);
            });

            // Selektions-Rechteck
            if (isSelecting) {
                drawCtx.fillStyle = "rgba(59, 130, 246, 0.2)";
                drawCtx.strokeStyle = "rgba(59, 130, 246, 0.8)";
                drawCtx.lineWidth = 1;
                drawCtx.fillRect(selStart.x, selStart.y, selEnd.x - selStart.x, selEnd.y - selStart.y);
                drawCtx.strokeRect(selStart.x, selStart.y, selEnd.x - selStart.x, selEnd.y - selStart.y);
            }
        }

        function saveSnapshot() { history.push(JSON.parse(JSON.stringify(shapes))); redoHistory = []; }
        function undoLast() { curveStep = 0; if (history.length > 0) { redoHistory.push(JSON.parse(JSON.stringify(shapes))); shapes = history.pop(); selectedShapes = []; redrawAll(); } updateStatus(); }
        function redoLast() { curveStep = 0; if (redoHistory.length > 0) { history.push(JSON.parse(JSON.stringify(shapes))); shapes = redoHistory.pop(); selectedShapes = []; redrawAll(); } updateStatus(); }
        function clearDrawings() { curveStep = 0; shapes = []; history = []; redoHistory = []; selectedShapes = []; drawCtx.clearRect(0, 0, 550, 380); updateStatus(); }
        function getPos(e) { 
            const rect = drawCanvas.getBoundingClientRect(); 
            const scaleX = drawCanvas.width / rect.width;
            const scaleY = drawCanvas.height / rect.height;
            return { 
                x: Math.round((e.clientX - rect.left) * scaleX), 
                y: Math.round((e.clientY - rect.top) * scaleY) 
            }; 
        }

        // Hilfsfunktion für Touch-Koordinaten auf dem Smartphone
        function getTouchPos(e) {
            const rect = drawCanvas.getBoundingClientRect();
            const scaleX = drawCanvas.width / rect.width;
            const scaleY = drawCanvas.height / rect.height;
            const touch = e.touches[0] || e.changedTouches[0];
            return {
                x: Math.round((touch.clientX - rect.left) * scaleX),
                y: Math.round((touch.clientY - rect.top) * scaleY)
            };
        }

        // Vollbild-Steuerung und visuelle Anpassung
        function toggleFullscreen() {
            if (!document.fullscreenElement) {
                document.documentElement.requestFullscreen().catch(err => {
                    alert("Vollbild wird von deinem Browser auf diesem Gerät leider nicht unterstützt.");
                });
            } else {
                if (document.exitFullscreen) {
                    document.exitFullscreen();
                }
            }
        }
        
        document.addEventListener("fullscreenchange", function() {
            const container = document.getElementById('board-container');
            if (document.fullscreenElement) {
                // Skaliert das Spielfeld proportional auf die volle Bildschirmgröße hoch
                const scale = Math.min(window.innerWidth / 570, (window.innerHeight - 100) / 400);
                container.style.transform = `scale(${scale})`;
                container.style.transformOrigin = 'top center';
                container.style.margin = '20px auto 0 auto';
            } else {
                // Setzt das Feld beim Verlassen wieder exakt in die Ursprungsform zurück
                container.style.transform = 'none';
                container.style.margin = '0';
            }
        });

        function getHitHandle(pos) {
            // Auf Touch-Geräten nutzen wir deutlich größere Radien (30px / 35px) zum "Anfassen"
            const rDot = 30;
            const rHandle = 35; 
            
            for (let i = shapes.length - 1; i >= 0; i--) {
                let s = shapes[i];
                if (s.type === 'dot' || s.type === 'text' || s.type === 'utensil') {
                    if (Math.hypot(s.x - pos.x, s.y - pos.y) <= rDot) return { shape: s, handle: 'center' };
                } else if (s.type === 'line' || s.type === 'dashed') {
                    if (Math.hypot(s.x1 - pos.x, s.y1 - pos.y) <= rHandle) return { shape: s, handle: 'start' };
                    if (Math.hypot(s.x2 - pos.x, s.y2 - pos.y) <= rHandle) return { shape: s, handle: 'end' };
                    let midX = (s.x1 + s.x2) / 2; let midY = (s.y1 + s.y2) / 2;
                    if (Math.hypot(midX - pos.x, midY - pos.y) <= rHandle) return { shape: s, handle: 'center' };
                } else if (s.type === 'curve') {
                    if (Math.hypot(s.x0 - pos.x, s.y0 - pos.y) <= rHandle) return { shape: s, handle: 'start' };
                    if (Math.hypot(s.cx - pos.x, s.cy - pos.y) <= rHandle) return { shape: s, handle: 'control' };
                    if (Math.hypot(s.x2 - pos.x, s.y2 - pos.y) <= rHandle) return { shape: s, handle: 'end' };
                    let midX = (s.x0 + s.x2) / 2; let midY = (s.y0 + s.y2) / 2;
                    if (Math.hypot(midX - pos.x, midY - pos.y) <= rHandle) return { shape: s, handle: 'center' };
                }
            } return null;
        }

        function downloadSketch() {
            selectedShapes = []; redrawAll();
            const combinedCanvas = document.createElement('canvas'); combinedCanvas.width = 550; combinedCanvas.height = 380;
            const combCtx = combinedCanvas.getContext('2d');
            combCtx.drawImage(pitchCanvas, 0, 0); combCtx.drawImage(drawCanvas, 0, 0);
            const link = document.createElement('a'); link.download = 'taktik_skizze.png'; link.href = combinedCanvas.toDataURL('image/png'); link.click();
        }

        // --- MAUS EVENTS ---
        
        drawCanvas.addEventListener('dblclick', (e) => {
            const pos = getPos(e);
            const hit = getHitHandle(pos);
            if (hit) {
                saveSnapshot();
                shapes = shapes.filter(s => s !== hit.shape);
                selectedShapes = selectedShapes.filter(s => s !== hit.shape);
                isDragging = false;
                dragTarget = null;
                redrawAll();
                statusBar.innerText = "🗑️ Symbol gelöscht!";
            }
        });

        drawCanvas.addEventListener('mousedown', (e) => {
            const pos = getPos(e); 
            
            // Mobile-Platzierung ausführen, falls ein Symbol ausgewählt ist
            if (selectedMobileItem) {
                saveSnapshot();
                let newShape;
                if (selectedMobileItem.type === 'dot') {
                    newShape = { type: 'dot', x: pos.x, y: pos.y, color: selectedMobileItem.subtypeOrColor };
                } else if (selectedMobileItem.type === 'utensil') {
                    newShape = { type: 'utensil', uType: selectedMobileItem.subtypeOrColor, x: pos.x, y: pos.y, color: selectedMobileItem.overrideColor || '#ffffff' };
                }
                if (newShape) {
                    shapes.push(newShape);
                    selectedShapes = [newShape];
                }
                redrawAll();
                return;
            }

            const hit = getHitHandle(pos);
            if (activeTool === 'move') {
                if (hit) {
                    saveSnapshot(); 
                    isDragging = true; 
                    dragTarget = hit; 
                    dragTarget.lastX = pos.x; 
                    dragTarget.lastY = pos.y; 
                    
                    if (!selectedShapes.includes(hit.shape)) {
                        selectedShapes = [hit.shape];
                    }
                    redrawAll();
                    return;
                } else {
                    selectedShapes = [];
                    isSelecting = true;
                    selStart = pos;
                    selEnd = pos;
                    redrawAll();
                    return;
                }
            }

            const drawColor = "#ffffff"; 
            if (activeTool === 'curve') {
                if (curveStep === 0) { curveP0 = pos; curveStep = 1; updateStatus(); } 
                else if (curveStep === 1) { curveP2 = pos; curveStep = 2; updateStatus(); } 
                else if (curveStep === 2) {
                    saveSnapshot();
                    let newShape = { type: 'curve', x0: curveP0.x, y0: curveP0.y, cx: pos.x, cy: pos.y, x2: curveP2.x, y2: curveP2.y, color: drawColor };
                    shapes.push(newShape);
                    selectedShapes = [];
                    curveStep = 0; 
                    redrawAll();
                }
            } else if (activeTool === 'line' || activeTool === 'dashed') { 
                isLineDrawing = true; 
                lineStart = pos; 
            }
        });

        drawCanvas.addEventListener('mousemove', (e) => {
            const pos = getPos(e); 
            const drawColor = "#ffffff";

            if (isDragging && dragTarget) {
                const dx = pos.x - dragTarget.lastX;
                const dy = pos.y - dragTarget.lastY;

                if (selectedShapes.length > 1 && selectedShapes.includes(dragTarget.shape)) {
                    selectedShapes.forEach(s => {
                        if (s.type === 'dot' || s.type === 'text' || s.type === 'utensil') { 
                            s.x += dx; s.y += dy; 
                        } else if (s.type === 'line' || s.type === 'dashed') { 
                            s.x1 += dx; s.y1 += dy; s.x2 += dx; s.y2 += dy; 
                        } else if (s.type === 'curve') { 
                            s.x0 += dx; s.y0 += dy; s.cx += dx; s.cy += dy; s.x2 += dx; s.y2 += dy; 
                        }
                    });
                } else {
                    const s = dragTarget.shape; 
                    const h = dragTarget.handle;
                    
                    if (s.type === 'dot' || s.type === 'text' || s.type === 'utensil') { 
                        s.x = pos.x; s.y = pos.y; 
                    }
                    else if (s.type === 'line' || s.type === 'dashed') { 
                        if (h === 'start') { s.x1 = pos.x; s.y1 = pos.y; } 
                        else if (h === 'end') { s.x2 = pos.x; s.y2 = pos.y; } 
                        else if (h === 'center') { s.x1 += dx; s.y1 += dy; s.x2 += dx; s.y2 += dy; }
                    }
                    else if (s.type === 'curve') { 
                        if (h === 'start') { s.x0 = pos.x; s.y0 = pos.y; } 
                        else if (h === 'control') { s.cx = pos.x; s.cy = pos.y; } 
                        else if (h === 'end') { s.x2 = pos.x; s.y2 = pos.y; } 
                        else if (h === 'center') { s.x0 += dx; s.y0 += dy; s.cx += dx; s.cy += dy; s.x2 += dx; s.y2 += dy; }
                    }
                }
                
                dragTarget.lastX = pos.x;
                dragTarget.lastY = pos.y;
                redrawAll();
            } else if (isSelecting) {
                selEnd = pos;
                redrawAll();
            } else if (activeTool === 'curve') {
                if (curveStep === 1) {
                    redrawAll(); drawCtx.strokeStyle = drawColor; drawCtx.lineWidth = 2; drawCtx.setLineDash([4, 4]); drawCtx.beginPath(); drawCtx.moveTo(curveP0.x, curveP0.y); drawCtx.lineTo(pos.x, pos.y); drawCtx.stroke(); drawCtx.setLineDash([]);
                } else if (curveStep === 2) {
                    redrawAll(); drawCtx.strokeStyle = drawColor; drawCtx.lineWidth = 4; drawCtx.beginPath(); drawCtx.moveTo(curveP0.x, curveP0.y); drawCtx.quadraticCurveTo(pos.x, pos.y, curveP2.x, curveP2.y); drawCtx.stroke(); drawArrowHead(drawCtx, pos.x, pos.y, curveP2.x, curveP2.y, drawColor);
                }
            } else if (isLineDrawing) {
                redrawAll(); drawCtx.strokeStyle = drawColor; drawCtx.lineWidth = 4; drawCtx.setLineDash(activeTool === 'dashed' ? [8, 6] : []); drawCtx.beginPath(); drawCtx.moveTo(lineStart.x, lineStart.y); drawCtx.lineTo(pos.x, pos.y); drawCtx.stroke(); drawCtx.setLineDash([]); drawArrowHead(drawCtx, lineStart.x, lineStart.y, pos.x, pos.y, drawColor);
            }
        });

        drawCanvas.addEventListener('mouseup', (e) => {
            const pos = getPos(e); 
            const drawColor = "#ffffff";
            if (isDragging) { 
                isDragging = false; 
                dragTarget = null; 
            } else if (isSelecting) {
                isSelecting = false;
                
                const minX = Math.min(selStart.x, selEnd.x);
                const maxX = Math.max(selStart.x, selEnd.x);
                const minY = Math.min(selStart.y, selEnd.y);
                const maxY = Math.max(selStart.y, selEnd.y);

                selectedShapes = shapes.filter(s => {
                    if (s.type === 'dot' || s.type === 'text' || s.type === 'utensil') {
                        return s.x >= minX && s.x <= maxX && s.y >= minY && s.y <= maxY;
                    } else if (s.type === 'line' || s.type === 'dashed') {
                        return s.x1 >= minX && s.x1 <= maxX && s.y1 >= minY && s.y1 <= maxY &&
                               s.x2 >= minX && s.x2 <= maxX && s.y2 >= minY && s.y2 <= maxY;
                    } else if (s.type === 'curve') {
                        return s.x0 >= minX && s.x0 <= maxX && s.y0 >= minY && s.y0 <= maxY &&
                               s.x2 >= minX && s.x2 <= maxX && s.y2 >= minY && s.y2 <= maxY;
                    }
                    return false;
                });
                
                redrawAll();
                if (selectedShapes.length > 0) {
                    statusBar.innerText = `✅ ${selectedShapes.length} Objekte markiert.`;
                } else {
                    updateStatus();
                }
            } else if (isLineDrawing) { 
                isLineDrawing = false; 
                saveSnapshot(); 
                let newShape = { type: activeTool, x1: lineStart.x, y1: lineStart.y, x2: pos.x, y2: pos.y, color: drawColor };
                shapes.push(newShape); 
                selectedShapes = []; 
                redrawAll(); 
            }
        });

        // --- HILFSFUNKTION & TOUCH-STEUERUNG FÜR SMARTPHONES ---
        drawCanvas.addEventListener('touchstart', (e) => {
            if (e.touches.length === 0) return;
            const pos = getTouchPos(e);
            
            if (activeTool === 'multiselect') {
                const hit = getHitHandle(pos);
                if (hit) {
                    if (selectedShapes.includes(hit.shape)) {
                        selectedShapes = selectedShapes.filter(s => s !== hit.shape);
                    } else {
                        selectedShapes.push(hit.shape);
                    }
                    redrawAll();
                    statusBar.innerText = `☑️ ${selectedShapes.length} Objekt(e) markiert.`;
                }
                return;
            }

            if (activeTool === 'move') {
                const hit = getHitHandle(pos);
                if (hit) {
                    saveSnapshot();
                    isDragging = true;
                    dragTarget = hit;
                    dragTarget.lastX = pos.x;
                    dragTarget.lastY = pos.y;
                    if (!selectedShapes.includes(hit.shape)) {
                        selectedShapes = [hit.shape];
                    }
                    redrawAll();
                }
                return;
            }

            if (activeTool === 'line' || activeTool === 'dashed') {
                isLineDrawing = true;
                lineStart = pos;
            }
        }, { passive: true });

        drawCanvas.addEventListener('touchmove', (e) => {
            if (e.touches.length === 0) return;
            const pos = getTouchPos(e);

            if (isDragging && dragTarget) {
                const dx = pos.x - dragTarget.lastX;
                const dy = pos.y - dragTarget.lastY;

                if (selectedShapes.length > 1 && selectedShapes.includes(dragTarget.shape)) {
                    selectedShapes.forEach(s => {
                        if (s.type === 'dot' || s.type === 'text' || s.type === 'utensil') { 
                            s.x += dx; s.y += dy; 
                        } else if (s.type === 'line' || s.type === 'dashed') { 
                            s.x1 += dx; s.y1 += dy; s.x2 += dx; s.y2 += dy; 
                        } else if (s.type === 'curve') { 
                            s.x0 += dx; s.y0 += dy; s.cx += dx; s.cy += dy; s.x2 += dx; s.y2 += dy; 
                        }
                    });
                } else {
                    const s = dragTarget.shape; 
                    const h = dragTarget.handle;
                    
                    if (s.type === 'dot' || s.type === 'text' || s.type === 'utensil') { 
                        s.x = pos.x; s.y = pos.y; 
                    } else if (s.type === 'line' || s.type === 'dashed') { 
                        if (h === 'start') { s.x1 = pos.x; s.y1 = pos.y; } 
                        else if (h === 'end') { s.x2 = pos.x; s.y2 = pos.y; } 
                        else if (h === 'center') { s.x1 += dx; s.y1 += dy; s.x2 += dx; s.y2 += dy; }
                    } else if (s.type === 'curve') { 
                        if (h === 'start') { s.x0 = pos.x; s.y0 = pos.y; } 
                        else if (h === 'control') { s.cx = pos.x; s.cy = pos.y; } 
                        else if (h === 'end') { s.x2 = pos.x; s.y2 = pos.y; } 
                        else if (h === 'center') { s.x0 += dx; s.y0 += dy; s.cx += dx; s.cy += dy; s.x2 += dx; s.y2 += dy; }
                    }
                }
                dragTarget.lastX = pos.x;
                dragTarget.lastY = pos.y;
                redrawAll();
            } else if (isLineDrawing) {
                redrawAll();
                drawCtx.strokeStyle = "#ffffff";
                drawCtx.lineWidth = 4;
                drawCtx.setLineDash(activeTool === 'dashed' ? [8, 6] : []);
                drawCtx.beginPath();
                drawCtx.moveTo(lineStart.x, lineStart.y);
                drawCtx.lineTo(pos.x, pos.y);
                drawCtx.stroke();
                drawCtx.setLineDash([]);
                drawArrowHead(drawCtx, lineStart.x, lineStart.y, pos.x, pos.y, "#ffffff");
            }
        }, { passive: true });

        drawCanvas.addEventListener('touchend', (e) => {
            if (isDragging) {
                isDragging = false;
                dragTarget = null;
            } else if (isLineDrawing) {
                isLineDrawing = false;
                saveSnapshot();
                if (e.changedTouches.length > 0) {
                    const pos = getTouchPos(e);
                    let newShape = { type: activeTool, x1: lineStart.x, y1: lineStart.y, x2: pos.x, y2: pos.y, color: "#ffffff" };
                    shapes.push(newShape);
                    selectedShapes = [];
                }
                redrawAll();
            }
        }, { passive: true });

        drawPitch(); updateStatus();
    </script>
    </body>
    </html>
    """
    zeige_html(html_code, height=640, auto_hoehe=True)

# --- INTELLIGENTER JSON-SLICER ---
def extract_json_array(text):
    import json
    text = text.strip()
    if "```" in text:
        text = re.sub(r"```[a-zA-Z]*\n?", "", text).replace("```", "").strip()
        
    # Plan A: Wenn die KI sauberes JSON liefert, direkt durchwinken
    try:
        json.loads(text)
        return text
    except Exception:
        pass
        
    # Plan B (Der Ausputzer): Ignoriert alle Fehler und fischt nur die echten JSON-Objekte raus
    objekte = []
    decoder = json.JSONDecoder()
    idx = 0
    while idx < len(text):
        start = text.find('{', idx)
        if start == -1:
            break
        try:
            # raw_decode liest genau EIN valides Objekt und sagt uns, wo es endet
            obj, parsed_len = decoder.raw_decode(text[start:])
            objekte.append(json.dumps(obj))
            idx = start + parsed_len
        except Exception:
            idx = start + 1
            
    if objekte:
        return "[" + ", ".join(objekte) + "]"
        
    return text
# ==============================================================================
# 2. STABILE KI-ABFRAGE (MIT SICHERHEITS-CHECK & FEHLER-DETEKTOR)
# ==============================================================================
# ==============================================================================
# DYNAMISCHE KI-ABFRAGE (OFFLINE-SICHER)
# ==============================================================================
GEMINI_SONDERMODELLE = ("tts", "image", "embedding", "embed", "live", "audio", "vision", "computer-use",
                        "robotics", "aqa", "learnlm", "gemma", "imagen", "veo", "thinking-exp", "native")

def sortiere_gemini_modelle(modell_namen):
    """Sortiert die Modelle, die Google für den Key anbietet: stabiles Flash zuerst, neueste Version zuerst.
    Sprach-, Bild- und Spezialmodelle werden ausgelassen, weil sie keine Trainingspläne schreiben können."""
    def version(name):
        treffer = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
        return float(treffer.group(1)) if treffer else 0.0

    def rang(name):
        n = name.lower()
        if "flash" in n and "lite" not in n:
            familie = 0      # schnell und gut: erste Wahl
        elif "flash-lite" in n:
            familie = 1      # sehr schnell, etwas schwächer
        elif "pro" in n:
            familie = 2      # stark, aber langsamer und mit kleinerem Gratis-Limit
        else:
            familie = 3
        vorschau = 1 if ("preview" in n or "exp" in n) else 0  # Vorschau-Modelle nur als Ersatz
        alias = 0 if "latest" in n or not re.search(r"-\d{3}$|-\d{2}-\d{4}$", n) else 1  # Kurzname vor Datumsversion
        return (vorschau, familie, -version(n), alias, n)

    passende = [m for m in modell_namen
                if "gemini" in m.lower() and not any(s in m.lower() for s in GEMINI_SONDERMODELLE)]
    return sorted(passende, key=rang)

def get_gemini_json_text(prompt, api_key, datei=None):
  # datei (optional): {'mime_type': ..., 'data': base64-Text} für PDF- oder Bild-Import
  key = api_key.strip()

  # 1. Schneller Offline-Check vor dem Netzwerkaufruf
  try:
    requests.get('https://1.1.1.1', timeout=1.5)
  except Exception:
    raise Exception("📡 Du bist aktuell offline. Der KI-Planer benötigt eine Internetverbindung. Du kannst aber alle gespeicherten Übungen und Pläne offline nutzen!")

  # 2. Direkt bei Google abfragen, welche Modelle für deinen Key JETZT exakt existieren
  # Der Key wird im Header mitgeschickt (nicht in der Adresse), damit er nicht in Logs landet
  key_header = {'x-goog-api-key': key}
  list_url = 'https://generativelanguage.googleapis.com/v1beta/models'
  try:
    res = requests.get(list_url, headers=key_header, params={'pageSize': 1000}, timeout=10)
    if res.status_code != 200:
      list_url = 'https://generativelanguage.googleapis.com/v1/models'
      res = requests.get(list_url, headers=key_header, params={'pageSize': 1000}, timeout=10)

    if res.status_code != 200:
      raise Exception(f'API-Key abgelehnt (Status {res.status_code})')

    data = res.json()
    # Nur Modelle filtern, die für Textgenerierung freigeschaltet sind
    available_models = [
        m['name']
        for m in data.get('models', [])
        if 'generateContent' in m.get('supportedGenerationMethods', [])
    ]

    if not available_models:
      raise Exception(
          'Kein freigeschaltetes Gemini-Modell für diesen API-Key gefunden.'
      )
  except Exception as e:
    raise Exception(f'Modell-Liste konnte nicht geladen werden: {e}')

  # 2. Reihenfolge: Google schaltet alte Modelle regelmäßig ab, deshalb keine feste Liste,
  #    sondern die Modelle, die der Key gerade anbietet, nach Eignung sortieren
  sorted_models = sortiere_gemini_modelle(available_models)
  if not sorted_models:
    raise Exception('Kein passendes Gemini-Textmodell für diesen API-Key gefunden.')

  api_version = 'v1beta' if 'v1beta' in list_url else 'v1'
  last_err = ''

  # 3. Schleife NUR durch die Modelle, die Google wirklich für dich gelistet hat
  for model_name in sorted_models:
    url = f'https://generativelanguage.googleapis.com/{api_version}/{model_name}:generateContent'
    payload = {
        'contents': [{'parts': ([{'inline_data': datei}] if datei else []) + [{'text': prompt}]}],
        'generationConfig': {'responseMimeType': 'application/json'},
    }

    try:
      response = requests.post(url, json=payload, headers=key_header, timeout=90 if datei else 25)

      if response.status_code == 200:
        res_data = response.json()
        if 'candidates' in res_data and res_data['candidates']:
          cand = res_data['candidates'][0]
          grund = cand.get('finishReason', '')
          if grund == 'SAFETY':
            last_err = f'{model_name}: Wegen Sicherheitsfilter blockiert'
            continue
          # Alle Textteile einsammeln (Denk-Teile der KI auslassen)
          parts = cand.get('content', {}).get('parts', [])
          text = ''.join(
              p.get('text', '') for p in parts
              if isinstance(p, dict) and not p.get('thought')
          )
          if text.strip():
            return text
          # Leere Antwort: nicht aufgeben, sondern nächstes Modell versuchen
          last_err = f'{model_name}: Leere Antwort ({grund or "ohne Grund"})'
          continue
        else:
          blockiert = res_data.get('promptFeedback', {}).get('blockReason', '')
          last_err = f'{model_name}: Keine Antwort erhalten ({blockiert or "ohne Grund"})'
          continue
      elif response.status_code == 429:
        last_err = f'{model_name}: Gratis-Limit erreicht (429)'
        continue
      else:
        last_err = f'{model_name}: HTTP {response.status_code}'
    except Exception as e:
      last_err = str(e)
      continue

  raise Exception(
      f'Kein verfügbares Modell konnte die Anfrage verarbeiten. Letzter Status:'
      f' {last_err}'
  )

# --- KI-KONTEXT: PRINZIPIEN & ÜBUNGEN AUS DER APP ---
PRINZIPIEN_THEMA = "🎯 Aus unseren Prinzipien"

def kuerze_text(text, max_len):
    text = " ".join(str(text or "").split())
    return text if len(text) <= max_len else text[:max_len].rstrip() + " …"

def baue_prinzipien_kontext(prinzipien):
    """Fasst die Team-DNA als Text für die KI zusammen (nur lesen, nichts wird gespeichert)."""
    zeilen = []
    for p in (prinzipien or [])[:40]:
        if not isinstance(p, dict) or not p.get("title"):
            continue
        pos = p.get("positions", ["Alle"])
        pos_str = ", ".join(pos) if isinstance(pos, list) else str(pos)
        zusatz = f" | Positionen: {pos_str}" if pos_str and pos_str != "Alle" else ""
        zeilen.append(f"- {p.get('title')} [{p.get('category', '-')}{zusatz}]: {kuerze_text(p.get('desc', ''), 400)}")
    return "\n".join(zeilen)

def waehle_kontext_uebungen(uebungen, thema, anzahl=6):
    """Sucht bis zu 'anzahl' Übungen aus der Sammlung, zum Thema passende zuerst."""
    liste = [u for u in (uebungen or []) if isinstance(u, dict) and u.get("name")]
    woerter = [w for w in str(thema).lower().replace("&", " ").split() if len(w) > 3]
    def treffer(u):
        text = f"{u.get('name', '')} {u.get('phase', '')} {u.get('schwerpunkt', '')} {u.get('aufbau', '')}".lower()
        return sum(1 for w in woerter if w in text)
    liste = liste[::-1]  # neueste zuerst
    liste.sort(key=treffer, reverse=True)
    return liste[:anzahl]

def baue_uebungs_kontext(uebungen, thema):
    zeilen = []
    for u in waehle_kontext_uebungen(uebungen, thema):
        zeilen.append(f"- {u.get('name')} [{u.get('phase', '-')}]: {kuerze_text((u.get('aufbau', '') + ' Coaching: ' + u.get('coaching', '')) if u.get('coaching') else u.get('aufbau', ''), 300)}")
    return "\n".join(zeilen)

def baue_ki_kontext_block(prinzipien, uebungen, thema):
    """Gemeinsamer Prompt-Baustein für Taktikquiz und Wochenchallenge."""
    teile = []
    p_text = baue_prinzipien_kontext(prinzipien)
    if p_text:
        teile.append("### UNSERE TEAM-PRINZIPIEN (VERBINDLICH):\n" + p_text + "\n"
                     "REGELN DAZU:\n"
                     "- Diese Prinzipien sind verbindlich. Nichts in deiner Antwort darf ihnen widersprechen.\n"
                     "- Eine als richtig markierte Antwort muss immer zu den Prinzipien passen.\n"
                     "- Falsche Antwortoptionen dürfen nie wie ein erlaubtes Verhalten in unserem Team wirken: Jede falsche Option muss einem Prinzip widersprechen oder in der Situation klar schlechter sein.\n"
                     "- Verwende die Begriffe aus den Prinzipien, damit die Spieler sie wiedererkennen.\n"
                     "- Wenn ein Thema in den Prinzipien nicht geregelt ist, bleib allgemein und erfinde keine neuen Teamregeln.")
    u_text = baue_uebungs_kontext(uebungen, thema)
    if u_text:
        teile.append("### ÜBUNGEN AUS UNSEREM TRAINING (ALS BEZUG NUTZEN):\n" + u_text + "\n"
                     "- Nutze diese Übungen gern als Bezug, damit die Spieler Inhalte aus dem Training wiedererkennen.")
    return "\n\n".join(teile)

# --- ECHTE GEMINI KI-GENERATOREN ---
def generiere_echte_ki_fragen(thema, api_key, prinzipien=None, uebungen=None):
    if not api_key: return None
    try:
        kontext = baue_ki_kontext_block(prinzipien, uebungen, thema)
        if thema == PRINZIPIEN_THEMA and prinzipien:
            thema_zeile = ("Erstelle exakt 2 Multiple-Choice-Taktikfragen für U13-Fußballer, die direkt unsere Team-Prinzipien abfragen "
                           "(jede Frage zu einem anderen Prinzip, möglichst als Spielsituation).\n")
        else:
            thema_zeile = f"Erstelle exakt 2 Multiple-Choice-Taktikfragen für U13-Fußballer zum Thema '{thema}'.\n"
        prompt = (thema_zeile +
                  (kontext + "\n\n" if kontext else "") +
                  "GIB AUSSCHLIESSLICH EIN SAUBERES JSON-ARRAY ZURÜCK!\n"
                  "Nutze KEINE Platzhalter. Generiere 2 echte, sofort spielbare Fragen.\n"
                  "SO BAUST DU DIE FALSCHEN ANTWORTEN (DISTRAKTOREN):\n"
                  "- Sie müssen plausibel klingen: typische Denkfehler oder Gewohnheiten, die U13-Spieler im Spiel wirklich zeigen.\n"
                  "- Keine Quatsch- oder Witzantworten und nichts, was man ohne Nachdenken ausschließen kann (z. B. 'Stehen bleiben', 'Abwarten').\n"
                  "- Alle Optionen sind ungefähr gleich lang und gleich konkret formuliert. Die richtige Antwort darf nicht durch Länge oder Detail auffallen.\n"
                  "- Gute Distraktoren sind halb richtig: richtige Idee, aber falscher Zeitpunkt, falscher Raum oder falsche Reihenfolge.\n"
                  "- Verteile die richtige Antwort zufällig auf A), B) oder C).\n"
                  "Im Feld \"prinzip\" nennst du den Titel des Prinzips, auf das sich die Frage stützt (oder \"-\", wenn keins passt).\n"
                  "Beispiel-Format:\n"
                  "[\n"
                  "  {\"question\": \"Wir verlieren den Ball am gegnerischen Strafraum. Was machst du als nächster Spieler?\", \"options\": [\"A) Erst in meine Position zurücklaufen und dann verteidigen\", \"B) Sofort den Ballführer attackieren und den Passweg zuschieben\", \"C) Den nächsten Gegenspieler eng decken und auf den Fehlpass warten\"], \"correct\": \"B) Sofort den Ballführer attackieren und den Passweg zuschieben\", \"points\": 10, \"prinzip\": \"Titel des Prinzips\"}\n"
                  "]")
        raw_text = get_gemini_json_text(prompt, api_key)
        
        # Abfangen: Wenn die KI absolut nichts antwortet
        if not raw_text or not raw_text.strip():
            raise ValueError("Die KI hat eine leere Antwort zurückgegeben.")
            
        extracted_text = extract_json_array(raw_text)
        if not extracted_text or not extracted_text.strip():
            raise ValueError("Es konnte kein JSON-Format in der Antwort gefunden werden.")
            
        parsed = json.loads(extracted_text)
        
        # Defensive Rückgabe, falls Gemini ein umschließendes Objekt gebaut hat
        if isinstance(parsed, dict):
            for k in ["items", "fragen", "questions"]:
                if k in parsed: 
                    parsed = parsed[k]
                    break
            else:
                parsed = [parsed]
        
        if not isinstance(parsed, list):
            parsed = [parsed]
            
        # Platzhalter rausfiltern und knallhart auf exakt 2 Fragen limitieren
        echte_fragen = [q for q in parsed if isinstance(q, dict) and q.get("question") and "..." not in q.get("question", "")]
        return echte_fragen[:2]
    except Exception as e: 
        st.error(f"KI-Fehler (Quiz): Bitte drücke den Button noch einmal. (Details: {e})")
        return None

def generiere_echte_ki_challenges(thema, api_key, prinzipien=None, uebungen=None):
    if not api_key: return None
    try:
        kontext = baue_ki_kontext_block(prinzipien, uebungen, thema)
        prompt = (f"Erstelle exakt 2 Wochen-Challenges für U13-Fußballer zum Thema '{thema}'.\n"
                  "Die Challenges machen die Spieler allein oder zu zweit zu Hause bzw. außerhalb des Trainings.\n" +
                  (kontext + "\n\n" if kontext else "") +
                  "GIB AUSSCHLIESSLICH EIN SAUBERES JSON-ARRAY ZURÜCK!\n"
                  "Nutze KEINE Platzhalter. Generiere 2 echte, sofort spielbare Challenges.\n"
                  "Im Feld \"bezug\" nennst du kurz, an welches Prinzip oder welche Übung die Challenge anknüpft (oder \"-\").\n"
                  "Beispiel-Format:\n"
                  "[\n"
                  "  {\"title\": \"100x Jonglieren ohne Bodenkontakt\", \"points\": 15, \"bezug\": \"-\"}\n"
                  "]")
        raw_text = get_gemini_json_text(prompt, api_key)
        
        if not raw_text or not raw_text.strip():
            raise ValueError("Die KI hat eine leere Antwort zurückgegeben.")
            
        extracted_text = extract_json_array(raw_text)
        if not extracted_text or not extracted_text.strip():
            raise ValueError("Es konnte kein JSON-Format in der Antwort gefunden werden.")
            
        parsed = json.loads(extracted_text)
        
        if isinstance(parsed, dict):
            for k in ["items", "challenges"]:
                if k in parsed: 
                    parsed = parsed[k]
                    break
            else:
                parsed = [parsed]
                
        if not isinstance(parsed, list):
            parsed = [parsed]
            
        # Platzhalter rausfiltern und knallhart auf exakt 2 Challenges limitieren
        echte_challenges = [c for c in parsed if isinstance(c, dict) and c.get("title") and "..." not in c.get("title", "")]
        return echte_challenges[:2]
    except Exception as e: 
        st.error(f"KI-Fehler (Challenge): Bitte drücke den Button noch einmal. (Details: {e})")
        return None

# ==============================================================================
# 3. GENERATOR FÜR TRAININGSPLAN (MIT DIAGNOSE & ANTI-KOPIER-SPERRE)
# ==============================================================================
# --- STANDARD-RAHMENBEDINGUNGEN DES KI-PLANERS (im Planer änderbar) ---
STANDARD_FELD = "Viertelfeld (ca. 35x50 m)"
STANDARD_MATERIAL = "max. 2 Jugendtore, 4 Minitore, Hütchen und Stangen"
STANDARD_DAUER_ANTEILE = [15, 20, 15, 25, 25]  # Prozent der Gesamtzeit je Phase

# Gedächtnis: Sollen erzeugte Pläne dauerhaft in der Datenbank gespeichert werden?
# True = im neuen Feld "ki_plan_verlauf" der Datenbank (von Pascal am 17.12.2026 freigegeben)
KI_VERLAUF_SPEICHERN = True
KI_VERLAUF_MAX = 8

def berechne_phasen_dauer(gesamt_min):
    """Verteilt die Gesamtzeit auf die 5 Phasen (gerundet auf 5 Minuten)."""
    dauer = [max(5, int(round(gesamt_min * a / 100 / 5)) * 5) for a in STANDARD_DAUER_ANTEILE]
    dauer[-1] = max(5, dauer[-1] + (gesamt_min - sum(dauer)))
    return dauer

def lade_ki_verlauf():
    """Die letzten erzeugten Pläne (neueste zuerst)."""
    if KI_VERLAUF_SPEICHERN:
        return st.session_state.data.get("ki_plan_verlauf", [])
    return st.session_state.get("ki_plan_verlauf", [])

def merke_ki_plan(plan, schwerpunkt=""):
    """Speichert einen neuen Plan im Gedächtnis (Datum, Schwerpunkt, Übungsnamen je Phase)."""
    eintrag = {
        "datum": datetime.now().strftime("%Y-%m-%d"),
        "schwerpunkt": schwerpunkt,
        "uebungen": [f"{u.get('phase_title', '')}: {u.get('exercise_name', '')}" for u in plan
                     if u.get("exercise_name") and not str(u.get("exercise_name")).startswith(("Nicht generiert", "Fehler"))],
    }
    if not eintrag["uebungen"]:
        return
    verlauf = [eintrag] + list(lade_ki_verlauf())
    verlauf = verlauf[:KI_VERLAUF_MAX]
    if KI_VERLAUF_SPEICHERN:
        st.session_state.data["ki_plan_verlauf"] = verlauf
        speichere_daten(st.session_state.data)
    else:
        st.session_state["ki_plan_verlauf"] = verlauf

def waehle_vorlagen_uebungen(db_exercises, phasen_index, schwerpunkt="", anzahl=3):
    """Sucht passende Übungen einer Phase aus der Sammlung, bei Schwerpunkt passende zuerst."""
    phase_name = PHASEN_NAMEN[phasen_index].lower()
    kurz = phase_name.split(":")[-1].strip().split(" ")[0]  # z. B. "aufwärmen", "passspiel"
    passende = []
    for ex in db_exercises:
        ex_phase = str(ex.get("phase", ex.get("phase_title", ""))).lower()
        if ex_phase and (ex_phase in phase_name or phase_name in ex_phase or kurz in ex_phase):
            passende.append(ex)
    if schwerpunkt:
        sw = schwerpunkt.lower()
        passende.sort(key=lambda e: sw not in f"{e.get('name', '')} {e.get('schwerpunkt', '')} {e.get('aufbau', '')}".lower())
    else:
        passende = passende[::-1]  # neueste zuerst
    return passende[:anzahl]

def erstelle_ki_planer_prompt(anzahl_spieler, gewaehlte_phasen_bool, db_exercises, anzahl_tw="Egal",
                              schwerpunkt="", feld=STANDARD_FELD, material=STANDARD_MATERIAL,
                              phasen_dauer=None, verlauf=None):
    """Baut den KI-Prompt inklusive Spieler-, Torhüter-, Zeit- und Material-Vorgaben auf."""
    if isinstance(gewaehlte_phasen_bool, bool):
        gewaehlte_phasen_bool = [True, True, True, True, gewaehlte_phasen_bool]
    schwerpunkt = (schwerpunkt or "").strip()
    phasen_dauer = phasen_dauer or berechne_phasen_dauer(90)

    # Vorlagen aus der Trainer-Datenbank: je angeforderter Phase bis zu 3 Übungen MIT Inhalt
    vorlagen_bloecke = []
    for idx, aktiv in enumerate(gewaehlte_phasen_bool):
        if not aktiv:
            continue
        for ex in waehle_vorlagen_uebungen(db_exercises or [], idx, schwerpunkt):
            inhalt = re.sub(r"\s+", " ", str(ex.get("aufbau", "")) + (" Coaching: " + str(ex.get("coaching")) if ex.get("coaching") else "")).strip()[:400]
            vorlagen_bloecke.append(f"- {PHASEN_NAMEN[idx]} | {ex.get('name', 'Übung')} ({ex.get('spieler', '-')}): {inhalt}")
    db_kontext = "\n".join(vorlagen_bloecke) if vorlagen_bloecke else "Noch keine passenden Übungen in der Datenbank vorhanden."

    anzufordernde_phasen = []
    for idx, (titel, aktiv) in enumerate(zip(PHASEN_NAMEN, gewaehlte_phasen_bool), 1):
        if aktiv:
            anzufordernde_phasen.append(f'- Phase {idx}: "{titel}" (Dauer: {phasen_dauer[idx - 1]} Minuten)')
    phasen_text = "\n".join(anzufordernde_phasen)

    if schwerpunkt:
        schwerpunkt_text = (f"### SCHWERPUNKT DER EINHEIT: {schwerpunkt}\n"
                            "- Alle Phasen sollen diesen Schwerpunkt aufgreifen und logisch aufeinander aufbauen "
                            "(von einfach/isoliert zu komplex/spielnah).\n"
                            "- Halte die Inhalte altersgerecht und einfach erklärbar.\n")
    else:
        schwerpunkt_text = ("### SCHWERPUNKT DER EINHEIT: keiner (freies Training)\n"
                            "- Plane abwechslungsreiche, spielerische Übungen mit viel Ballkontakt und Spaß, ohne festes Taktikthema.\n")

    if verlauf:
        zeilen = []
        for v in verlauf[:KI_VERLAUF_MAX]:
            sw = f" (Schwerpunkt: {v.get('schwerpunkt')})" if v.get("schwerpunkt") else ""
            zeilen.append(f"- {v.get('datum', '')}{sw}: " + "; ".join(v.get("uebungen", [])))
        verlauf_text = ("### BEREITS TRAINIERT (letzte Einheiten, NICHT wiederholen):\n" + "\n".join(zeilen) +
                        "\n- Wähle andere Übungen und Organisationsformen als oben. Wiederhole keine Übungsnamen.\n")
    else:
        verlauf_text = ""

    return f"""
Erstelle hochqualitative, altersgerechte Fußball-Übungen für eine U13-Mannschaft (Goldenes Lernalter).
RAHMENBEDINGUNGEN FÜR JEDE ÜBUNG:
- Feldgröße: {feld}. Gebe bei den Übungen konkrete Meter-Maße an, die optimal in dieses Feld passen!
- Spieleranzahl: {anzahl_spieler} Feldspieler. Alle Spieler müssen durchgängig aktiv sein (Vermeidung von langen Warteschlangen).
- Verfügbare Torhüter (TW): {anzahl_tw}. (Passe die Tore/Zielformen strikt an die Anzahl der Torhüter an! Bei 0 TW nutze Minitore/Dribbellinien, bei 1 TW z. B. 1 Jugendtor + Minitore als Konterziele, bei 2 TW 2 Jugendtore).
- Verfügbares Material: {material}. Plane absolut nichts, was dieses Material übersteigt.
- Gesamtdauer: {sum(phasen_dauer)} Minuten. Halte die angegebene Dauer je Phase ein (inkl. Erklärung und Pausen).

{schwerpunkt_text}
{verlauf_text}
### DEINE INSPIRATIONSQUELLE (ÜBUNGEN AUS DER TRAINER-DATENBANK):
{db_kontext}

### REGELN FÜR DIE ÜBUNGS-GENERIERUNG:
- Lass dich vom Stil, den Organisationsformen und dem Niveau der Datenbank-Übungen inspirieren.
- Bringe aber gleichzeitig frische, neue Ideen und clevere Abwandlungen ein, damit das Training für die U13 spannend bleibt!
- Kopiere keine Datenbank-Übung 1:1, sondern erschaffe neue Varianten.

ERSTELLE NEUE ÜBUNGEN AUSSCHLIESSLICH FÜR FOLGENDE PHASEN:
{phasen_text}

AUSGABE FORMAT (GIB AUSSCHLIESSLICH EIN VALIDES JSON ARRAY FÜR DIE ANGEFORDERTEN PHASEN ZURÜCK!):
[
  {{
    "phase_num": 1,
    "phase_title": "Phase 1: Aufwärmen",
    "exercise_name": "Name der Übung",
    "dauer_min": {phasen_dauer[0]},
    "spieler_bereich": "{max(anzahl_spieler - 2, 2)}-{anzahl_spieler + 2} Spieler",
    "tw_info": "{anzahl_tw}",
    "setup_text": "Aufbau...",
    "flow_text": "Ablauf...",
    "coaching_points": "Tipps..."
  }}
]
"""

def generiere_ki_einheit_5_phasen(anzahl_spieler, gewaehlte_phasen_bool, api_key, db_exercises=None, alter_plan=None, anzahl_tw="Egal",
                                  schwerpunkt="", feld=STANDARD_FELD, material=STANDARD_MATERIAL, phasen_dauer=None, verlauf=None):
    if isinstance(gewaehlte_phasen_bool, bool):
        gewaehlte_phasen_bool = [True, True, True, True, gewaehlte_phasen_bool]

    if not any(gewaehlte_phasen_bool):
        st.warning("Bitte wähle mindestens eine Phase zum Generieren aus!")
        return alter_plan or []

    prompt = erstelle_ki_planer_prompt(anzahl_spieler, gewaehlte_phasen_bool, db_exercises or [], anzahl_tw,
                                       schwerpunkt, feld, material, phasen_dauer, verlauf)
    raw_text = ""
    try:
        raw_text = get_gemini_json_text(prompt, api_key)
        cleaned = raw_text.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```[a-zA-Z]*\n", "", cleaned)
            cleaned = re.sub(r"\n```$", "", cleaned)
            
        neue_uebungen = json.loads(cleaned)
        neue_map = {u.get("phase_num"): u for u in neue_uebungen if "phase_num" in u}
        
        finaler_plan = []
        for idx in range(1, 6):
            ist_aktiv = gewaehlte_phasen_bool[idx - 1]
            
            if ist_aktiv:
                match = neue_map.get(idx)
                if not match and neue_uebungen:
                    match = neue_uebungen.pop(0)
                    match["phase_num"] = idx
                    match["phase_title"] = PHASEN_NAMEN[idx - 1]
                
                if match:
                    finaler_plan.append(match)
                else:
                    finaler_plan.append({
                        "phase_num": idx, "phase_title": PHASEN_NAMEN[idx - 1],
                        "exercise_name": "Fehler bei Generierung", "setup_text": "-", "flow_text": "-", "coaching_points": "-"
                    })
            else:
                if alter_plan and len(alter_plan) >= idx and alter_plan[idx - 1]:
                    finaler_plan.append(alter_plan[idx - 1])
                else:
                    finaler_plan.append({
                        "phase_num": idx, "phase_title": PHASEN_NAMEN[idx - 1],
                        "exercise_name": "Nicht generiert (Abgewählt)", "setup_text": "-", "flow_text": "-", "coaching_points": "-"
                    })
                    
        return finaler_plan

    except json.decoder.JSONDecodeError:
        st.error("JSON-Lesefehler! Die KI hat keinen sauberen Code geliefert.")
        st.info(f"Die Roh-Antwort der KI war:\n{raw_text}")
        return alter_plan
    except Exception as e:
        st.error(f"Fehler bei KI-Generierung: {e}")
        return alter_plan

# --- FUNKTION: KI-TRAININGSPLAN ÜBER CHAT ANPASSEN ---
def anpassung_ki_einheit_chat(aktueller_plan, user_msg, api_key, feld=STANDARD_FELD, material=STANDARD_MATERIAL):
    if not api_key: return None
    
    plan_json_str = json.dumps(aktueller_plan, ensure_ascii=False)
    prompt = f"""
Du bist ein Fußballexperte für eine U13.
Hier ist der aktuelle 5-Phasen Trainingsplan im JSON-Format:
{plan_json_str}

Der Trainer hat folgenden Änderungswunsch zu diesem Plan:
"{user_msg}"

Passe den Plan entsprechend an. 
Bedenke unsere Ressourcen: {feld}, {material}. Behalte die Dauer je Phase (dauer_min) bei, außer der Trainer wünscht etwas anderes.

GIB AUSSCHLIESSLICH EIN SAUBERES JSON-ARRAY ZURÜCK!
Die Struktur muss exakt so bleiben, wie du sie erhalten hast (mit allen 5 Phasen, phase_num, exercise_name, etc.).
"""
    try:
        raw_text = get_gemini_json_text(prompt, api_key)
        cleaned = extract_json_array(raw_text)
        angepasster_plan = json.loads(cleaned)
        
        # Sicherstellen, dass das Ergebnis eine Liste ist
        if isinstance(angepasster_plan, dict):
            for k in ["plan", "phasen", "exercises"]:
                if k in angepasster_plan:
                    angepasster_plan = angepasster_plan[k]
                    break
            else:
                angepasster_plan = [angepasster_plan]
                
        return angepasster_plan
    except Exception as e:
        st.error(f"Fehler bei der KI-Chat-Anpassung: {e}")
        return None

# ==============================================================================
# 2. SKIZZEN-GENERATOR FÜR EINE EINZELNE ÜBUNG (AUF KNOPFDRUCK)
# ==============================================================================
def generiere_ki_skizze(uebungs_text, api_key):
    prompt = f"""
    Erstelle EINE hochdetaillierte Taktik-Skizze für folgende Fußball-Übung auf einem Viertelfeld.
    ÜBUNG: {uebungs_text}

    REGELN FÜR DEN SVG-CODE (STRIKT EINHALTEN!):
    - Valider HTML SVG-Code, viewBox='0 0 500 350'.
    - Rasen (fill='#2e7d32'), Meter-Angaben, Spieler (gelb/rot), Hütchen (orange), Pfeile.
    - GIB AUSSCHLIESSLICH EIN GÜLTIGES JSON-OBJEKT ZURÜCK!
    - Nutze im SVG-Code AUSSCHLIESSLICH einfache Anführungszeichen (').

    Format-Vorlage:
    {{
      "svg_code": "<svg viewBox='0 0 500 350'>...dein code...</svg>"
    }}
    """
    raw_text = ""
    try:
        raw_text = get_gemini_json_text(prompt, api_key)
        
        # Plan A: Versuchen, das JSON sauber zu laden
        try:
            data = json.loads(extract_json_array(raw_text))
            svg = ""
            if isinstance(data, list) and len(data) > 0:
                svg = data[0].get("svg_code", "")
            elif isinstance(data, dict):
                svg = data.get("svg_code", "")
        except Exception:
            svg = ""
            
        # Plan B (Der Libero): Wenn JSON kaputt ist, holen wir uns das SVG direkt aus dem Text
        if not svg or "<svg" not in svg:
            match = re.search(r"(<svg.*?</svg>)", raw_text, re.IGNORECASE | re.DOTALL)
            if match:
                # Escape-Zeichen aus kaputtem JSON entfernen (nur hier, damit gültiges JSON nicht beschädigt wird)
                svg = match.group(1).replace('\\"', '"').replace("\\'", "'").replace("\\n", " ").replace("\\/", "/")
                
        if not svg:
            raise ValueError("Kein <svg> Tag im generierten Code gefunden.")
            
        return svg
    except Exception as e:
        st.error(f"Fehler bei Skizzen-Generierung: {e}")
        with st.expander("🔍 Fehleranalyse: Was hat die KI geantwortet?"):
            st.code(raw_text)
        return None

# ==============================================================================
# IMPORT: ÜBUNG AUS PDF ODER SCREENSHOT (z. B. ADVANCE FOOTBALL)
# ==============================================================================
IMPORT_DATEITYPEN = {"pdf": "application/pdf", "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg"}
IMPORT_MAX_MB = 15  # Gemini nimmt Dateien bis ca. 20 MB direkt an
SKIZZEN_UTENSILIEN = ("ball", "cone", "pole", "minigoal", "minigoal_v", "largegoal", "largegoal_v")
SKIZZEN_VORLAGEN = ("Plain", "EinTor", "ZweiTore")
TW_OPTIONEN = ["Egal", "Ohne TW (0)", "1 TW", "2 TW"]
# Halbe Breite / Höhe der Board-Elemente (für die Prüfung auf Überschneidungen)
SKIZZEN_MASSE = {"ball": (7, 7), "cone": (11, 11), "pole": (5, 16), "minigoal": (22, 7), "minigoal_v": (7, 22),
                 "largegoal": (47, 12), "largegoal_v": (12, 47)}
DREH_TAUSCH = {"minigoal": "minigoal_v", "minigoal_v": "minigoal", "largegoal": "largegoal_v", "largegoal_v": "largegoal"}

def _skizzen_zahl(wert, maximum):
    """Macht aus einer KI-Koordinate eine Zahl innerhalb des Feldes (0 bis maximum)."""
    try:
        zahl = float(wert)
    except (TypeError, ValueError):
        return None
    return round(min(max(zahl, 0), maximum), 1)

def drehe_skizze_quer(formen):
    """Dreht eine hochkant gezeichnete Skizze (380 breit x 550 hoch) um 90 Grad ins Querformat (550 x 380).
    Oben wird links, Tore wechseln von waagerecht auf senkrecht."""
    def punkt(x, y):
        try:
            return float(y), 380 - float(x)
        except (TypeError, ValueError):
            return None, None
    gedreht = []
    for s in formen or []:
        if not isinstance(s, dict):
            continue
        s = dict(s)
        for kx, ky in (("x", "y"), ("x1", "y1"), ("x2", "y2"), ("x0", "y0"), ("cx", "cy")):
            if kx in s and ky in s:
                s[kx], s[ky] = punkt(s[kx], s[ky])
        if s.get("type") == "utensil" and s.get("uType") in DREH_TAUSCH:
            s["uType"] = DREH_TAUSCH[s["uType"]]
        gedreht.append(s)
    return gedreht

def _text_breite(text):
    """Ungefähre Breite einer Board-Beschriftung (fette Arial, 15 px)."""
    breiten = {" ": 4.5, "-": 5.5, ".": 4.5, ",": 4.5, "m": 13.5, "x": 8.5}
    return sum(breiten.get(z, 8.8) for z in str(text)) + 2

def _text_box(x, y, text):
    """Fläche, die eine Board-Beschriftung belegt (fette Schrift 15 px, beginnt 10 px links vom Punkt)."""
    return (x - 10, y - 8, x - 10 + _text_breite(text), y + 8)

def _boxen_der_elemente(formen):
    """Flächen aller Elemente außer Beschriftungen, damit Texte ihnen ausweichen können."""
    boxen = []
    for s in formen:
        t = s.get("type")
        if t == "dot":
            boxen.append((s["x"] - 13, s["y"] - 13, s["x"] + 13, s["y"] + 13))
            if s.get("label"):
                boxen.append((s["x"] + 6, s["y"] + 4, s["x"] + 10 + 8 * len(s["label"]), s["y"] + 20))
        elif t == "utensil":
            bw, bh = SKIZZEN_MASSE.get(s["uType"], (10, 10))
            boxen.append((s["x"] - bw, s["y"] - bh, s["x"] + bw, s["y"] + bh))
        elif t in ("line", "dashed", "curve"):
            # Pfeile als Kette kleiner Flächen entlang der Linie
            if t == "curve":
                punkte = [((1 - u) ** 2 * s["x0"] + 2 * (1 - u) * u * s["cx"] + u ** 2 * s["x2"],
                           (1 - u) ** 2 * s["y0"] + 2 * (1 - u) * u * s["cy"] + u ** 2 * s["y2"]) for u in [i / 12 for i in range(13)]]
            else:
                punkte = [(s["x1"] + (s["x2"] - s["x1"]) * u, s["y1"] + (s["y2"] - s["y1"]) * u) for u in [i / 12 for i in range(13)]]
            for px, py in punkte:
                boxen.append((px - 4, py - 4, px + 4, py + 4))
    return boxen

def _ueberlappung(a, b):
    breite = min(a[2], b[2]) - max(a[0], b[0])
    hoehe = min(a[3], b[3]) - max(a[1], b[1])
    return breite * hoehe if breite > 0 and hoehe > 0 else 0

def entzerre_beschriftungen(formen):
    """Schiebt Beschriftungen so, dass sie keine Spieler, Tore, Pfeile oder andere Texte überdecken."""
    belegt = _boxen_der_elemente(formen)
    versatz = [(0, 0)] + [(dx, dy) for abstand in (16, 32, 48, 64) for dx, dy in
                          ((0, -abstand), (0, abstand), (abstand * 2, 0), (-abstand * 2, 0),
                           (abstand * 2, -abstand), (-abstand * 2, -abstand), (abstand * 2, abstand), (-abstand * 2, abstand))]
    for s in formen:
        if s.get("type") != "text":
            continue
        # Feldmaße: nur auf freien Plätzen außerhalb des Spielfeldes, sonst ganz weglassen (stehen ja im Ablauf)
        if "rand_orte" in s:
            feld = s.pop("feld", None)
            platz = None
            for ox, oy in s.pop("rand_orte"):
                box = _text_box(ox, oy, s["text"])
                if box[0] < 2 or box[1] < 2 or box[2] > 548 or box[3] > 378:
                    continue
                if feld and _ueberlappung(box, (feld[0] - 3, feld[1] - 3, feld[2] + 3, feld[3] + 3)) > 0:
                    continue
                if all(_ueberlappung(box, b) == 0 for b in belegt):
                    platz = (ox, oy)
                    break
            if platz:
                s["x"], s["y"] = round(platz[0], 1), round(platz[1], 1)
                belegt.append(_text_box(s["x"], s["y"], s["text"]))
            else:
                s["_weg"] = True
            continue
        beste, beste_wert = None, None
        orte = [(s["x"], s["y"])] + [tuple(o) for o in s.pop("ersatz", [])]
        for (ox, oy), (dx, dy) in [(o, v) for v in versatz for o in orte]:
            x, y = ox + dx, oy + dy
            box = _text_box(x, y, s["text"])
            if box[0] < 2 or box[1] < 2 or box[2] > 548 or box[3] > 378:
                continue
            wert = sum(_ueberlappung(box, b) for b in belegt)
            if beste_wert is None or wert < beste_wert:
                beste, beste_wert = (x, y), wert
            if wert == 0:
                break
        if beste:
            s["x"], s["y"] = round(beste[0], 1), round(beste[1], 1)
        belegt.append(_text_box(s["x"], s["y"], s["text"]))
    formen[:] = [s for s in formen if not s.get("_weg")]
    return formen

def entzerre_spieler(formen, mindestabstand=24):
    """Schiebt Spieler auseinander, die sich nach dem Umrechnen überdecken (z. B. in Warteschlangen)."""
    punkte = [s for s in formen if s.get("type") == "dot"]
    for _ in range(40):
        bewegt = False
        for i, a in enumerate(punkte):
            for b in punkte[i + 1:]:
                dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                abstand = (dx * dx + dy * dy) ** 0.5
                if abstand < mindestabstand:
                    if abstand < 0.5:
                        dx, dy, abstand = 1.0, 0.3, 1.04
                    schub = (mindestabstand - abstand) / 2 + 0.5
                    ux, uy = dx / abstand, dy / abstand
                    a["x"], a["y"] = a["x"] - ux * schub, a["y"] - uy * schub
                    b["x"], b["y"] = b["x"] + ux * schub, b["y"] + uy * schub
                    for p in (a, b):
                        p["x"] = round(min(max(p["x"], 12), 538), 1)
                        p["y"] = round(min(max(p["y"], 12), 368), 1)
                    bewegt = True
        if not bewegt:
            break
    return formen

def bereinige_board_skizze(formen, vorlage="Plain"):
    """Behält nur gültige Skizzen-Elemente mit Koordinaten im Feld und gibt den Board-Code (JSON-Text) zurück."""
    sauber = []
    for s in (formen or [])[:120]:
        if not isinstance(s, dict):
            continue
        typ = s.get("type")
        farbe = str(s.get("color", "#ffffff"))
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", farbe):
            farbe = "#ffffff"
        if typ == "dot":
            x, y = _skizzen_zahl(s.get("x"), 550), _skizzen_zahl(s.get("y"), 380)
            if x is not None and y is not None:
                punkt = {"type": "dot", "x": x, "y": y, "color": farbe}
                label = re.sub(r"[<>]", "", str(s.get("label", "") or "")).strip()[:3]
                if label:
                    punkt["label"] = label
                sauber.append(punkt)
        elif typ in ("line", "dashed"):
            werte = [_skizzen_zahl(s.get(k), 550 if k.startswith("x") else 380) for k in ("x1", "y1", "x2", "y2")]
            if None not in werte:
                sauber.append({"type": typ, "x1": werte[0], "y1": werte[1], "x2": werte[2], "y2": werte[3], "color": farbe})
        elif typ == "curve":
            werte = [_skizzen_zahl(s.get(k), 550 if k.startswith(("x", "cx")) else 380) for k in ("x0", "y0", "cx", "cy", "x2", "y2")]
            if None not in werte:
                sauber.append({"type": "curve", "x0": werte[0], "y0": werte[1], "cx": werte[2], "cy": werte[3],
                               "x2": werte[4], "y2": werte[5], "color": farbe})
        elif typ == "text":
            x, y = _skizzen_zahl(s.get("x"), 550), _skizzen_zahl(s.get("y"), 380)
            text = re.sub(r"[<>]", "", str(s.get("text", ""))).replace("\n", " ")[:30]
            if x is not None and y is not None and text.strip():
                eintrag = {"type": "text", "x": x, "y": y, "text": text, "color": farbe}
                if isinstance(s.get("ersatz"), list):
                    eintrag["ersatz"] = [o for o in s["ersatz"] if isinstance(o, list) and len(o) == 2][:3]
                if isinstance(s.get("rand_orte"), list):
                    eintrag["rand_orte"] = [o for o in s["rand_orte"] if isinstance(o, list) and len(o) == 2][:20]
                    eintrag["feld"] = s.get("feld")
                sauber.append(eintrag)
        elif typ == "utensil" and s.get("uType") in SKIZZEN_UTENSILIEN:
            x, y = _skizzen_zahl(s.get("x"), 550), _skizzen_zahl(s.get("y"), 380)
            if x is not None and y is not None:
                sauber.append({"type": "utensil", "uType": s["uType"], "x": x, "y": y, "color": farbe})
    if not sauber:
        return ""
    entzerre_spieler(sauber)
    entzerre_beschriftungen(sauber)
    vorlage = vorlage if vorlage in SKIZZEN_VORLAGEN else "Plain"
    sauber.append({"type": "meta", "template": vorlage})
    return json.dumps(sauber, ensure_ascii=False, separators=(",", ":"))

def zaehle_skizze(formen):
    """Zählt die gezeichneten Elemente, um sie mit dem Bestand zu vergleichen, den die KI vorher gezählt hat."""
    formen = [s for s in (formen or []) if isinstance(s, dict)]
    def utensil(*arten):
        return sum(1 for s in formen if s.get("type") == "utensil" and s.get("uType") in arten)
    return {
        "grosse_tore": utensil("largegoal", "largegoal_v"),
        "minitore": utensil("minigoal", "minigoal_v"),
        "spieler": sum(1 for s in formen if s.get("type") == "dot"),
        "pfeile": sum(1 for s in formen if s.get("type") in ("line", "dashed", "curve")),
    }

SKIZZEN_PRUEF_NAMEN = {"grosse_tore": "große Tore", "minitore": "Minitore", "spieler": "Spieler (inkl. TW und Trainer)", "pfeile": "Pfeile"}

def vergleiche_mit_bestand(bestand, formen):
    """Liste der Abweichungen zwischen gezähltem Bestand und gezeichneter Skizze."""
    gezeichnet = zaehle_skizze(formen)
    abweichungen = []
    for schluessel, name in SKIZZEN_PRUEF_NAMEN.items():
        try:
            soll = int((bestand or {}).get(schluessel, gezeichnet[schluessel]))
        except (TypeError, ValueError):
            continue
        if soll != gezeichnet[schluessel]:
            abweichungen.append(f"{name}: {soll} gezählt, aber {gezeichnet[schluessel]} gezeichnet")
    return abweichungen

def _pdf_farbe_zu_team(farbe):
    """Ordnet eine Strichfarbe aus der PDF einer Spielerfarbe im Board zu."""
    r, g, b = (list(farbe) + [0, 0, 0])[:3]
    if r > 0.8 and g < 0.35 and b < 0.35:
        return "#ef4444"   # rot (O)
    if r > 0.85 and 0.45 <= g <= 0.85 and b < 0.45:
        return "#f97316"   # orange
    if b > 0.6 and r < 0.4:
        return "#3b82f6"   # blau
    if 0.25 <= r <= 0.6 and g < r and b < g + 0.05:
        return "#92400e"   # braun
    return "#ffffff"

def lese_pdf_skizze(datei_bytes):
    """Liest die Skizze einer PDF direkt aus der Vektorgrafik: Feld, Tore, Spieler, Hütchen, Bälle, Nummern und Maße.
    Gibt None zurück, wenn pymupdf fehlt oder die Skizze nur als Bild in der PDF steckt (dann übernimmt die KI)."""
    try:
        import pymupdf
    except ImportError:
        try:
            import fitz as pymupdf
        except ImportError:
            return None
    try:
        seite = pymupdf.open(stream=datei_bytes, filetype="pdf")[0]
        zeichnungen = seite.get_drawings()
        textteile = [s for b in seite.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]]
    except Exception:
        return None

    def ist_grau_schwarz(f):
        return f is not None and max(f[:3]) - min(f[:3]) < 0.08 and max(f[:3]) < 0.6

    # 1. Spielfeld: lange schwarze gestrichelte Linien der Außenlinie
    feldlinien = [z["rect"] for z in zeichnungen
                  if "".join(i[0] for i in z["items"]) == "l" and ist_grau_schwarz(z.get("color"))
                  and str(z.get("dashes", "[]")).strip()[:2] not in ("[]", "")
                  and max(z["rect"].width, z["rect"].height) > 60]
    if len(feldlinien) < 2:
        return None
    fx0, fy0 = min(r.x0 for r in feldlinien), min(r.y0 for r in feldlinien)
    fx1, fy1 = max(r.x1 for r in feldlinien), max(r.y1 for r in feldlinien)
    if fx1 - fx0 < 40 or fy1 - fy0 < 40:
        return None
    rand = 0.25 * max(fx1 - fx0, fy1 - fy0)

    def in_skizze(x, y):
        return fx0 - rand <= x <= fx1 + rand and fy0 - rand <= y <= fy1 + rand

    hoch = (fy1 - fy0) > (fx1 - fx0)
    if hoch:   # Board hochkant 380 x 550, wird später gedreht
        bw, bh, ziel = 380, 550, (45, 80, 335, 470)
    else:
        bw, bh, ziel = 550, 380, (80, 75, 470, 305)

    def board(x, y):
        bx = ziel[0] + (x - fx0) / (fx1 - fx0) * (ziel[2] - ziel[0])
        by = ziel[1] + (y - fy0) / (fy1 - fy0) * (ziel[3] - ziel[1])
        return round(min(max(bx, 12), bw - 12), 1), round(min(max(by, 12), bh - 12), 1)

    tore, huetchen, spieler, baelle = [], [], [], []

    def neu(liste, x, y, abstand=3):
        return not any(abs(x - e[0]) < abstand and abs(y - e[1]) < abstand for e in liste)

    for z in zeichnungen:
        r = z["rect"]
        typ = "".join(i[0] for i in z["items"])
        strich, fuellung = z.get("color"), z.get("fill")
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if not in_skizze(cx, cy):
            continue
        gross, klein = max(r.width, r.height), min(r.width, r.height)
        # Tore: schwarze Rechtecke ohne Füllung
        if typ == "re" and ist_grau_schwarz(strich) and not fuellung and gross >= 25 and klein >= 10:
            tore.append((cx, cy, r.width >= r.height, gross > 50))
        # Hütchen: kleine Dreiecke MIT Rand (Pfeilspitzen haben keinen Rand)
        elif typ in ("lll", "lcl") and strich and 6 <= r.width <= 9 and 5 <= r.height <= 7:
            if neu(huetchen, cx, cy):
                huetchen.append((cx, cy))
        # Bälle: kleine schwarze gefüllte Kreise
        elif typ.startswith("cccc") and ist_grau_schwarz(fuellung) and gross <= 6:
            if neu(baelle, cx, cy):
                baelle.append((cx, cy))
        # Spieler X: graue Kreuze aus zwei Linien
        elif typ == "l" and ist_grau_schwarz(strich) and 7 <= r.width <= 13 and 7 <= r.height <= 13:
            if neu(spieler, cx, cy):
                spieler.append((cx, cy, "#facc15"))
        # Weitere Spieler: farbige Umrisse ohne Füllung (Kreise, Rauten, Quadrate, Sechsecke)
        elif strich and not ist_grau_schwarz(strich) and typ not in ("l", "lll", "lcl") \
                and (not fuellung or min(fuellung[:3]) > 0.95) and 8 <= gross <= 18:
            if neu(spieler, cx, cy, 5):
                spieler.append((cx, cy, _pdf_farbe_zu_team(strich)))

    # Torhüter und Trainer stehen in der PDF als Text "TW" / "TR"
    beschriftet = []
    for s in textteile:
        text = s["text"].strip()
        x0, y0, x1, y1 = s["bbox"]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if text in ("TW", "TR") and in_skizze(cx, cy):
            spieler.append((cx, cy, "#000000" if text == "TW" else "#ffffff"))
            beschriftet.append((len(spieler) - 1, text))

    # Nummern (kleine Ziffern) dem nächsten Spieler als Index zuordnen
    labels = {i: t for i, t in beschriftet}
    for s in textteile:
        text = s["text"].strip()
        x0, y0, x1, y1 = s["bbox"]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if re.fullmatch(r"\d{1,2}", text) and s["size"] <= 13 and in_skizze(cx, cy) and spieler:
            abst, idx = min(((cx - p[0]) ** 2 + (cy - p[1]) ** 2, i) for i, p in enumerate(spieler))
            if abst <= 20 ** 2:
                labels[idx] = (labels.get(idx, "") if labels.get(idx) in ("TW", "TR") else "") + text

    # Pfeile: schwarze Linien/Kurven, an deren Ende eine Pfeilspitze sitzt
    spitzen = []
    for z in zeichnungen:
        r = z["rect"]
        typ = "".join(i[0] for i in z["items"])
        if typ == "lll" and not z.get("color") and ist_grau_schwarz(z.get("fill")) and max(r.width, r.height) <= 8:
            spitzen.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))

    def im_feld(p):
        return fx0 - 3 <= p[0] <= fx1 + 3 and fy0 - 3 <= p[1] <= fy1 + 3

    pfeile = []
    for z in zeichnungen:
        typ = "".join(i[0] for i in z["items"])
        if not (ist_grau_schwarz(z.get("color")) and (z.get("width") or 1) <= 1.5 and z["items"]) or z.get("fill"):
            continue
        if not (typ == "l" or (set(typ) <= {"l", "c"} and "c" in typ)):
            continue
        a = (z["items"][0][1].x, z["items"][0][1].y)
        b = (z["items"][-1][-1].x, z["items"][-1][-1].y)
        laenge = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        if laenge < 6 or laenge > 0.9 * max(fx1 - fx0, fy1 - fy0) or not (im_feld(a) or im_feld(b)):
            continue
        def naechste_spitze(p):
            return min((((p[0] - t[0]) ** 2 + (p[1] - t[1]) ** 2) ** 0.5 for t in spitzen), default=99)
        if naechste_spitze(b) <= 7:
            pass
        elif naechste_spitze(a) <= 7:
            a, b = b, a
        else:
            continue
        gestrichelt = str(z.get("dashes", "[]")).strip()[:2] not in ("[]", "")
        art, kontrolle = ("dashed" if gestrichelt else "line"), None
        if "c" in typ:
            # Wellenlinie (Dribbling/Lauf) -> gerader Laufweg. Nur ein echter Bogen wird zur Kurve.
            punkte = [(p.x, p.y) for item in z["items"] for p in item[1:] if hasattr(p, "x")]
            dx, dy = (b[0] - a[0]) / laenge, (b[1] - a[1]) / laenge
            abw = [(px - a[0]) * dy - (py - a[1]) * dx for px, py in punkte]
            deutlich = [d for d in abw if abs(d) > 1.5]
            gleiche_seite = deutlich and (all(d > 0 for d in deutlich) or all(d < 0 for d in deutlich))
            if gleiche_seite and max(abs(d) for d in deutlich) > 0.18 * laenge:
                weit = max(punkte, key=lambda p: abs((p[0] - a[0]) * dy - (p[1] - a[1]) * dx))
                kontrolle = (2 * weit[0] - (a[0] + b[0]) / 2, 2 * weit[1] - (a[1] + b[1]) / 2)
                art = "curve"
            else:
                art = "dashed"
        pfeile.append((art, a, b, kontrolle))

    formen = []
    for art, a, b, kontrolle in pfeile:
        (x1, y1), (x2, y2) = board(*a), board(*b)
        laenge_board = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        if laenge_board < 30 and laenge_board > 0:   # sehr kurze Pfeile verlängern, damit die Spitze sichtbar bleibt
            faktor = 30 / laenge_board
            x1, y1 = round(x2 - (x2 - x1) * faktor, 1), round(y2 - (y2 - y1) * faktor, 1)
        if art == "curve":
            cx, cy = board(*kontrolle)
            formen.append({"type": "curve", "x0": x1, "y0": y1, "cx": cx, "cy": cy, "x2": x2, "y2": y2, "color": "#ffffff"})
        else:
            formen.append({"type": art, "x1": x1, "y1": y1, "x2": x2, "y2": y2, "color": "#ffffff"})
    for cx, cy, quer, gross_tor in tore:
        x, y = board(cx, cy)
        art = ("largegoal" if gross_tor else "minigoal") + ("" if quer else "_v")
        formen.append({"type": "utensil", "uType": art, "x": x, "y": y})
    for cx, cy in huetchen:
        x, y = board(cx, cy)
        formen.append({"type": "utensil", "uType": "cone", "x": x, "y": y})
    for ecke in ((fx0, fy0), (fx1, fy0), (fx0, fy1), (fx1, fy1)):
        x, y = board(*ecke)
        if all(abs(x - f["x"]) > 12 or abs(y - f["y"]) > 12 for f in formen if f.get("uType") == "cone"):
            formen.append({"type": "utensil", "uType": "cone", "x": x, "y": y})
    for cx, cy in baelle:
        x, y = board(cx, cy)
        formen.append({"type": "utensil", "uType": "ball", "x": x, "y": y})
    for i, (cx, cy, farbe) in enumerate(spieler):
        x, y = board(cx, cy)
        punkt = {"type": "dot", "x": x, "y": y, "color": farbe}
        if labels.get(i):
            punkt["label"] = labels[i][:3]
        formen.append(punkt)

    # Feldmaße (z. B. "20-25 m"): senkrecht geschriebene Maße gehören zur Feldlänge (y), waagerechte zur Breite (x)
    masse = []
    for s in textteile:
        text = s["text"].strip()
        x0, y0, x1, y1 = s["bbox"]
        if re.fullmatch(r"\d+\s*(-\s*\d+)?\s*m", text) and in_skizze((x0 + x1) / 2, (y0 + y1) / 2):
            achse = "y" if (y1 - y0) > (x1 - x0) else "x"
            if all(a != achse for _, a in masse):
                masse.append((re.sub(r"(\d)\s*m$", r"\1 m", text), achse))

    return {"hoch": hoch, "breite": bw, "hoehe": bh, "formen": formen, "masse": masse, "pfeile": len(pfeile),
            "anzahl": {"grosse_tore": sum(1 for t in tore if t[3]), "minitore": sum(1 for t in tore if not t[3]),
                       "spieler": len(spieler), "huetchen": len(huetchen), "baelle": len(baelle)}}

def platziere_feldmasse(masse, hoch):
    """Bereitet Länge und Breite für die Seitenlinien vor: mittig, sonst daneben, immer außerhalb des Spielfeldes.
    Ist dort kein freier Platz, lässt die App das Maß in der Skizze weg (es steht dann nur im Ablauf)."""
    links, oben, rechts, unten = (80, 45, 470, 335) if hoch else (80, 75, 470, 305)
    texte = []
    for text, achse in masse:
        waagerecht = (achse == "x") != hoch   # Maß verläuft im fertigen Board waagerecht
        breite = _text_breite(text)
        mitte_x, mitte_y = (links + rechts) / 2 - breite / 2 + 10, (oben + unten) / 2
        if waagerecht:   # über der oberen Linie, sonst unter der unteren
            orte = [[mitte_x + dx, y] for y in (oben - 13, unten + 15) for dx in (0, -60, 60, -120, 120)]
        else:            # neben der rechten Linie, sonst neben der linken
            orte = [[x, mitte_y + dy] for x in (rechts + 14, links - 4 - breite + 10) for dy in (0, -40, 40, -80, 80)]
        texte.append({"type": "text", "x": round(orte[0][0], 1), "y": round(orte[0][1], 1), "text": text,
                      "color": "#000000", "rand_orte": orte, "feld": [links, oben, rechts, unten]})
    return texte

def pymupdf_verfuegbar():
    try:
        import pymupdf  # noqa: F401
        return True
    except ImportError:
        try:
            import fitz  # noqa: F401
            return True
        except ImportError:
            return False

def _frage_uebung_ab(prompt, datei, api_key):
    raw_text = get_gemini_json_text(prompt, api_key, datei=datei)
    daten = json.loads(extract_json_array(raw_text))
    if isinstance(daten, list):
        daten = next((d for d in daten if isinstance(d, dict) and d.get("name")), daten[0] if daten else {})
    if not isinstance(daten, dict):
        raise ValueError("Die KI hat keine lesbare Übung zurückgegeben.")
    return daten

def lese_uebung_aus_datei(datei_bytes, mime_type, api_key):
    """Lässt Gemini eine Übung (PDF oder Bild) auslesen und die Skizze ins Skizzenboard-Format übertragen.
    Die KI zählt erst alle Elemente und zeichnet dann. Passt die Zeichnung nicht zur Zählung, gibt es einen zweiten Versuch."""
    phasen_liste = ", ".join(f'"{p}"' for p in PHASEN_NAMEN)
    prompt = f"""
Du bekommst die Beschreibung einer Fußball-Übung (PDF oder Bild, z. B. von Advance Football) für eine U13-Mannschaft.
Lies die Übung aus und gib AUSSCHLIESSLICH ein JSON-Objekt in diesem Format zurück:
{{
  "name": "Name der Übung",
  "phase": eine dieser Phasen: {phasen_liste},
  "schwerpunkt": "kurzer Schwerpunkt, z. B. Passspiel unter Druck",
  "spieler": "Spieleranzahl, z. B. 8-12 Spieler",
  "tw": einer dieser Werte: "Egal", "Ohne TW (0)", "1 TW", "2 TW",
  "aufbau": "Ablauf und Variationen, siehe TEXTE unten",
  "coaching": "Coaching-Punkte, siehe TEXTE unten",
  "bestand": {{"grosse_tore": 0, "minitore": 0, "spieler": 0, "pfeile": 0, "huetchen": 0, "baelle": 0}},
  "ausrichtung": "quer" oder "hoch",
  "formen": [ ... Skizzen-Elemente, siehe unten ... ]
}}

TEXTE:
- "aufbau": Ablauf, Anpassungen und Variationen auf Deutsch, jeweils mit Überschrift (z. B. "ABLAUF:") und Spiegelstrichen.
  Erste Zeile: die Feldmaße aus der Skizze (z. B. "Feld: 20-25 m x 12-18 m").
- In "aufbau" UND "coaching" nennst du die Teams nach ihrer Farbe in der Skizze statt mit X und O:
  X wird zu "Gelb", O wird zu "Rot", mit Nummer z. B. X1 -> "Gelb 1", O2 -> "Rot 2", "die O" -> "die Roten".
  Weitere Teams heißen "Orange", "Blau" und "Braun" (Raute, Quadrat, Sechseck). TW bleibt TW, TR heißt "Trainer".
  Spielernummern schreibst du immer tiefgestellt direkt an den Namen: "Gelb₁", "Rot₂", "TW₁" (Zeichen ₀₁₂₃₄₅₆₇₈₉).
- "coaching": nur die Coaching-Punkte aus dem Abschnitt COACHING, als Spiegelstriche. Gibt es keinen Abschnitt COACHING,
  formuliere 2 bis 3 kurze Coaching-Punkte passend zum Ablauf.
- Lass Copyright-Hinweis, QR-Code, Logo und Seitenzahlen weg.
- Unser Platz: Viertelfeld, max. 2 Jugendtore, 4 Minitore, Hütchen und Stangen. Braucht die Übung mehr Tore oder ein
  größeres Feld, schreib am Ende eine Zeile "HINWEIS:" mit einem kurzen Vorschlag zur Anpassung.

"""
    prompt_ki_skizze = f"""
SCHRITT 1 – BESTAND ZÄHLEN (vor dem Zeichnen):
Geh die Skizze systematisch durch: erst die obere Kante, dann das Feld Zeile für Zeile, dann die untere Kante, dann links und rechts außerhalb.
Zähle dabei in "bestand":
- grosse_tore: große Tore (Rechteck/Bügel mit Torlinie, oft mit "TW" daneben). Auch Tore in der Feldmitte, Rücken an Rücken stehende Tore zählen einzeln.
- minitore: kleine Tore (kleine Bügel), oft paarweise an den Grundlinien.
- spieler: alle Spielersymbole (X, O, Rauten, Quadrate, Sechsecke) plus Torhüter (TW) plus Trainer (TR).
- pfeile: alle Pfeile und Wellenlinien mit Pfeilspitze.
- huetchen, baelle: Dreiecke und Bälle.
Achte besonders auf Tore an allen vier Seiten und in der Mitte. Ein übersehenes Tor macht die Übung unbrauchbar.

SCHRITT 2 – SKIZZE ZEICHNEN:
Zeichne GENAU die gezählten Elemente, nicht mehr und nicht weniger. Prüfe am Ende, ob die Anzahl in "formen" zum "bestand" passt.
- Ist das Spielfeld der Vorlage höher als breit: "ausrichtung": "hoch". Zeichne dann auf ein Board, das 380 breit und 550 hoch ist,
  das Spielfeld (meist gestrichelte Außenlinie) liegt bei x=45 bis 335 und y=70 bis 480. Die App dreht die Skizze danach selbst ins Querformat.
- Ist es breiter als hoch: "ausrichtung": "quer". Board 550 breit und 380 hoch, Spielfeld bei x=80 bis 470 und y=75 bis 305.
- x geht nach rechts, y nach unten. Behalte die Lage aller Elemente zueinander genau bei (oben bleibt oben).
- Markiere die 4 Ecken des Spielfeldes mit Hütchen (die zählen nicht zum Bestand).
- Spieler, Bälle und Trainer außerhalb des Feldes (z. B. Warteschlangen) kommen in den Rand daneben, mindestens 12 Punkte vom Board-Rand entfernt.
- Zonen- oder Startlinien ohne Pfeil (z. B. rote gestrichelte Linien) markierst du mit Hütchen an beiden Enden, KEINE Linie zeichnen,
  denn Linien bekommen im Board automatisch eine Pfeilspitze.
- Setze alle Tore selbst als Elemente an ihre Position.
Erlaubte Elemente (Farben als #rrggbb):
- Spieler: {{"type": "dot", "x": 100, "y": 200, "color": "#facc15", "label": "1"}}
  "label" ist die kleine Nummer (Index) am Spieler, z. B. "1" für X1 oder O1, "TW" beim Torwart, "TR" beim Trainer. Ohne Nummer: "label" weglassen.
  Farben: X / Kreuze = gelb #facc15, O / Kreise = rot #ef4444, Torwart (TW) = schwarz #000000,
  weitere Teams (Raute, Quadrat, Sechseck ...) = orange #f97316, blau #3b82f6, braun #92400e, Trainer (TR) = weiß #ffffff
- Ball (schwarze Punkte in der Vorlage): {{"type": "utensil", "uType": "ball", "x": 110, "y": 205}}
- Hütchen (Dreiecke in der Vorlage): {{"type": "utensil", "uType": "cone", "x": 60, "y": 60}}
- Stange: {{"type": "utensil", "uType": "pole", "x": 200, "y": 150}}
- Minitor (ca. 40 Punkte breit): uType "minigoal" (Öffnung nach oben oder unten) oder "minigoal_v" (Öffnung nach links oder rechts)
- Großes Tor (ca. 90 Punkte breit): uType "largegoal" (Öffnung nach oben oder unten) oder "largegoal_v" (Öffnung nach links oder rechts)
- Pass / Ballweg (durchgezogener Pfeil): {{"type": "line", "x1": 100, "y1": 200, "x2": 250, "y2": 120, "color": "#ffffff"}}
- Laufweg oder Dribbling (gestrichelter, gepunkteter oder gewellter Pfeil): {{"type": "dashed", "x1": ..., "y1": ..., "x2": ..., "y2": ..., "color": "#ffffff"}}
  Eine Wellenlinie ist nur die Darstellung eines Laufs mit Ball: als GERADEN dashed-Pfeil von Start bis Pfeilspitze zeichnen.
- Bogen: {{"type": "curve", "x0": ..., "y0": ..., "cx": ..., "cy": ..., "x2": ..., "y2": ..., "color": "#ffffff"}}
  NUR wenn der Weg insgesamt deutlich im Bogen verläuft (z. B. Lauf um ein Hütchen, angeschnittener Pass), nie für Wellenlinien.
- KEINE Texte in der Skizze: Spielernummern gehören ins "label", Feldmaße nur in den Ablauf-Text.
Höchstens 100 Elemente. Gibt es keine Skizze, lass "formen" leer.
"""
    datei = {"mime_type": mime_type, "data": base64.b64encode(datei_bytes).decode("ascii")}

    # Weg A: Vektor-PDF -> Tore, Spieler, Hütchen und Bälle exakt aus der PDF, die KI ergänzt nur die Pfeile
    vektor = lese_pdf_skizze(datei_bytes) if mime_type == "application/pdf" else None
    if vektor:
        prompt_vektor = prompt + """
SKIZZE:
Die Skizze wird automatisch exakt aus der PDF übernommen. Lass "formen" leer, "bestand" und "ausrichtung" kannst du weglassen.
"""
        daten = _frage_uebung_ab(prompt_vektor, datei, api_key)
        formen = list(vektor["formen"])
        if vektor["hoch"]:
            formen = drehe_skizze_quer(formen)
        formen += platziere_feldmasse(vektor.get("masse", []), vektor["hoch"])
        # Feldmaße immer auch im Ablauf
        if vektor.get("masse") and "feld" not in str(daten.get("aufbau", "")).lower()[:200]:
            daten["aufbau"] = "Feld: " + " x ".join(t for t, _ in vektor["masse"]) + "\n" + str(daten.get("aufbau", ""))
        return _baue_import_ergebnis(daten, formen, [], "pdf")

    # Weg B: Bild oder Bild-PDF -> die KI zählt und zeichnet alles selbst
    prompt = prompt + prompt_ki_skizze
    daten = _frage_uebung_ab(prompt, datei, api_key)
    abweichungen = vergleiche_mit_bestand(daten.get("bestand"), daten.get("formen"))

    # Zweiter Versuch, wenn Zeichnung und Zählung nicht zusammenpassen (z. B. ein Tor fehlt)
    if abweichungen:
        korrektur = (prompt + "\n\nKORREKTUR: In deinem ersten Versuch passte die Skizze nicht zum Bestand:\n- "
                     + "\n- ".join(abweichungen)
                     + "\nSieh dir die Skizze in der Datei noch einmal genau an, zähle neu und gib das vollständige JSON erneut aus.")
        try:
            daten2 = _frage_uebung_ab(korrektur, datei, api_key)
            abweichungen2 = vergleiche_mit_bestand(daten2.get("bestand"), daten2.get("formen"))
            if len(abweichungen2) <= len(abweichungen):
                daten, abweichungen = daten2, abweichungen2
        except Exception:
            pass  # erster Versuch bleibt bestehen

    formen = [f for f in (daten.get("formen") or []) if isinstance(f, dict) and f.get("type") != "text"]
    if str(daten.get("ausrichtung", "")).lower().startswith("hoch"):
        formen = drehe_skizze_quer(formen)
    quelle = "ki" if (mime_type != "application/pdf" or pymupdf_verfuegbar()) else "ki_ohne_pymupdf"
    return _baue_import_ergebnis(daten, formen, abweichungen, quelle)

TIEFGESTELLT = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

def nummern_tiefstellen(text):
    """Schreibt Spielernummern tiefgestellt: "Gelb 1" / "Gelb1" -> "Gelb₁", "TW 2" -> "TW₂", "X1" -> "X₁"."""
    return re.sub(r"\b(Gelb|Rot|Orange|Blau|Braun|TW|TR|X|O)\s?(\d{1,2})\b(?![.,]?\d|\s*(?:m\b|Min|Sek|%|x\b|-gegen))",
                  lambda m: m.group(1) + m.group(2).translate(TIEFGESTELLT), str(text))

def _baue_import_ergebnis(daten, formen, abweichungen, quelle):
    phase = daten.get("phase", "")
    tw = daten.get("tw", "Egal")
    return {
        "name": str(daten.get("name", "")).strip(),
        "phase": phase if phase in PHASEN_NAMEN else PHASEN_NAMEN[0],
        "schwerpunkt": str(daten.get("schwerpunkt", "")).strip(),
        "spieler": str(daten.get("spieler", "")).strip(),
        "tw": tw if tw in TW_OPTIONEN else "Egal",
        "aufbau": nummern_tiefstellen(str(daten.get("aufbau", "")).strip()),
        "coaching": nummern_tiefstellen(str(daten.get("coaching", "")).strip()),
        "grafik": bereinige_board_skizze(formen, "Plain"),
        "warnungen": abweichungen,
        "skizze_quelle": quelle,
    }

def render_pdf_import_bereich(api_key):
    """Bereich in der Übungssammlung: PDF oder Screenshot hochladen, von der KI auslesen lassen, prüfen, speichern."""
    with st.expander("📥 Übung aus PDF importieren (z. B. Advance Football)", expanded=False):
        st.caption("Lade die PDF einer Übung oder einen Screenshot hoch. Die KI liest Text und Skizze aus, "
                   "du prüfst alles und speicherst die Übung danach in deiner Sammlung.")
        datei = st.file_uploader("PDF oder Bild der Übung:", type=list(IMPORT_DATEITYPEN.keys()), key="pdf_import_datei")
        if datei is not None:
            if datei.size > IMPORT_MAX_MB * 1024 * 1024:
                st.error(f"Die Datei ist größer als {IMPORT_MAX_MB} MB. Bitte eine kleinere Datei oder einen Screenshot nehmen.")
            elif st.button("🔍 Übung mit KI auslesen", type="primary", key="pdf_import_start"):
                if not api_key:
                    st.error("Für den Import wird der Gemini-Key benötigt.")
                else:
                    endung = datei.name.rsplit(".", 1)[-1].lower()
                    with st.spinner("KI liest die Übung und zeichnet die Skizze nach..."):
                        try:
                            ergebnis = lese_uebung_aus_datei(datei.getvalue(), IMPORT_DATEITYPEN.get(endung, "application/pdf"), api_key)
                            st.session_state["pdf_import_ergebnis"] = ergebnis
                            st.session_state["pdf_import_nr"] = st.session_state.get("pdf_import_nr", 0) + 1
                        except Exception as e:
                            st.error(f"Import fehlgeschlagen: {e}")

        ergebnis = st.session_state.get("pdf_import_ergebnis")
        if not ergebnis:
            return
        nr = st.session_state.get("pdf_import_nr", 0)

        st.markdown("---")
        st.markdown("**Vorschau der umgewandelten Skizze:**")
        if ergebnis.get("skizze_quelle") == "pdf":
            st.success("✅ Tore, Spieler, Hütchen und Bälle wurden exakt aus der PDF übernommen, die Pfeile hat die KI ergänzt.")
        elif ergebnis.get("skizze_quelle") == "ki_ohne_pymupdf":
            st.info("ℹ️ Die Skizze hat die KI gezeichnet. Für exaktes Auslesen aus der PDF fehlt die Bibliothek pymupdf "
                    "(Zeile 'pymupdf' in requirements.txt ergänzen).")
        elif ergebnis.get("skizze_quelle") == "ki":
            st.info("ℹ️ Die Skizze steckt als Bild in der Datei und wurde deshalb von der KI nachgezeichnet. Bitte mit dem Original vergleichen.")
        if ergebnis.get("warnungen"):
            st.warning("⚠️ Die Skizze passt evtl. nicht ganz zur Vorlage (auch nach einem zweiten Versuch der KI):\n- "
                       + "\n- ".join(ergebnis["warnungen"]) + "\n\nBitte mit dem Original vergleichen und im Skizzenboard ergänzen.")
        if ergebnis.get("grafik"):
            if datei is not None and datei.type.startswith("image/"):
                c_orig, c_neu = st.columns(2)
                c_orig.image(datei.getvalue(), caption="Original", use_container_width=True)
                with c_neu:
                    render_taktik_viewer(ergebnis["grafik"], height=400)
            else:
                render_taktik_viewer(ergebnis["grafik"], height=400)
            st.caption("💡 Die KI trifft nicht jedes Detail. Kleine Korrekturen: Code unten kopieren, im Skizzenboard "
                       "über '📂 Import' einfügen, anpassen und den neuen Code hier wieder einsetzen.")
        else:
            st.info("Es konnte keine Skizze übertragen werden. Du kannst sie später im Skizzenboard zeichnen.")

        with st.form(f"pdf_import_form_{nr}"):
            i_name = st.text_input("Name der Übung:", value=ergebnis.get("name", ""))
            c_i1, c_i2 = st.columns([1, 1])
            with c_i1:
                i_phase = st.selectbox("Trainings-Phase:", PHASEN_NAMEN, index=PHASEN_NAMEN.index(ergebnis.get("phase", PHASEN_NAMEN[0])))
                i_players = st.text_input("Spieleranzahl:", value=ergebnis.get("spieler", ""))
            with c_i2:
                i_focus = st.text_input("Schwerpunkt:", value=ergebnis.get("schwerpunkt", ""))
                i_tw = st.selectbox("Verfügbare Torhüter (TW):", TW_OPTIONEN, index=TW_OPTIONEN.index(ergebnis.get("tw", "Egal")))
            aufbau_text = ergebnis.get("aufbau", "")
            if aufbau_text:
                aufbau_text += "\n\nQuelle: Advance Football"
            i_setup = st.text_area("Ablauf und Variationen:", value=aufbau_text, height=200)
            i_coaching = st.text_area("Coaching-Punkte:", value=ergebnis.get("coaching", ""), height=120)
            i_gfx = st.text_area("Taktik-Code (Skizze im Board-Format):", value=ergebnis.get("grafik", ""), height=80)

            c_s1, c_s2 = st.columns([1, 1])
            speichern = c_s1.form_submit_button("💾 Übung in Sammlung speichern", type="primary")
            verwerfen = c_s2.form_submit_button("✖️ Import verwerfen")

        if verwerfen:
            st.session_state.pop("pdf_import_ergebnis", None)
            st.rerun()
        if speichern:
            if not i_name.strip():
                st.error("Bitte gib der Übung einen Namen!")
            else:
                neue_id = max([x.get("id", 0) for x in st.session_state.data["exercises"]] + [0]) + 1
                st.session_state.data["exercises"].append({
                    "id": neue_id,
                    "name": i_name.strip(),
                    "phase": i_phase,
                    "schwerpunkt": i_focus.strip(),
                    "spieler": i_players.strip(),
                    "tw": i_tw,
                    "aufbau": i_setup.strip(),
                    "coaching": i_coaching.strip(),
                    "grafik": i_gfx.strip()
                })
                if speichere_daten(st.session_state.data):
                    st.session_state.pop("pdf_import_ergebnis", None)
                    st.toast("🎉 Übung importiert und gespeichert!", icon="📥")
                st.rerun()

# --- FUNKTION: BESTEHENDE ÜBUNG MIT KI ANPASSEN ---
def render_ki_anpassen_bereich(gemini_key):
    st.divider()
    st.markdown("### Bestehende Übung mit KI anpassen")
    st.caption("Wähle eine Übung aus deiner Sammlung und sage der KI, was geändert werden soll.")

    db_exercises = st.session_state.data.get("exercises", [])
    if not db_exercises:
        return

    options_map = {f"[{e.get('phase', 'Phase')}] {e.get('name', 'Übung')}": e for e in db_exercises}
    selected_label = st.selectbox("Übung zum Bearbeiten auswählen:", list(options_map.keys()))
    selected_ex = options_map[selected_label]

    aenderungswunsch = st.text_input("Was möchtest du an dieser Übung ändern?", placeholder="z. B. 'Passe die Übung für 11 Spieler an'")

    if st.button("🪄 Übung jetzt von KI umbauen lassen", type="primary"):
        if not aenderungswunsch:
            st.warning("Bitte gib zuerst einen Änderungswunsch ein!")
        elif not gemini_key:
            st.error("Kein Gemini API Key vorhanden!")
        else:
            with st.spinner("KI baut deine Übung um..."):
                modify_prompt = f"""
Du bist ein Fußballexperte. Passe die folgende Übung nach dem Wunsch des Trainers an.
URSPRÜNGLICHE ÜBUNG:
- Name: {selected_ex.get('name')}
- Phase: {selected_ex.get('phase')}
- Aufbau/Ablauf: {selected_ex.get('aufbau')}
- Coaching-Punkte: {selected_ex.get('coaching', '-')}

WUNSCH DES TRAINERS:
"{aenderungswunsch}"

Gib ausschließlich das Ergebnis im folgenden JSON-Format zurück:
{{
  "name": "Neuer/Angepasster Name",
  "phase": "{selected_ex.get('phase')}",
  "schwerpunkt": "{selected_ex.get('schwerpunkt')}",
  "spieler": "Spieleranzahl",
  "aufbau": "Neuer Aufbau und Ablauf...",
  "coaching": "Coaching-Punkte..."
}}
"""
                try:
                    res_raw = get_gemini_json_text(modify_prompt, gemini_key)
                    cleaned = res_raw.strip().replace("```json", "").replace("```", "")
                    res_json = json.loads(cleaned)
                    
                    neue_id = max([x.get("id", 0) for x in st.session_state.data["exercises"]] + [0]) + 1
                    res_json["id"] = neue_id
                    res_json["grafik"] = selected_ex.get("grafik", "")
                    
                    st.session_state.data["exercises"].append(res_json)
                    if speichere_daten(st.session_state.data):
                        st.success("🎉 Angepasste Übung als neue Variante in der Sammlung gespeichert!")
                    st.rerun()
                except Exception as err:
                    st.error(f"Fehler bei der KI-Anpassung: {err}")

# --- PIN-VERSCHLÜSSELUNG ---
# PINs werden nicht mehr im Klartext gespeichert, sondern als "pbkdf2$<Salz>$<Prüfwert>".
PIN_PRAEFIX = "pbkdf2$"
PIN_ANZEIGE_GESETZT = "🔒 gesetzt"

def ist_pin_verschluesselt(pin):
    return str(pin or "").startswith(PIN_PRAEFIX)

def verschluessele_pin(pin):
    """Wandelt eine Klartext-PIN in einen nicht umkehrbaren Prüfwert um."""
    salz = os.urandom(16).hex()
    pruefwert = hashlib.pbkdf2_hmac("sha256", str(pin).strip().encode("utf-8"), bytes.fromhex(salz), 200_000).hex()
    return f"{PIN_PRAEFIX}{salz}${pruefwert}"

def pruefe_pin(gespeichert, eingabe):
    """True, wenn die eingegebene PIN zur gespeicherten passt (verschlüsselt oder noch alter Klartext)."""
    gespeichert = str(gespeichert or "")
    eingabe = str(eingabe or "").strip()
    if not gespeichert or not eingabe:
        return False
    if ist_pin_verschluesselt(gespeichert):
        try:
            _, salz, pruefwert = gespeichert.split("$")
            neu = hashlib.pbkdf2_hmac("sha256", eingabe.encode("utf-8"), bytes.fromhex(salz), 200_000).hex()
            return hmac.compare_digest(neu, pruefwert)
        except ValueError:
            return False
    return hmac.compare_digest(gespeichert.encode("utf-8"), eingabe.encode("utf-8"))

# --- CLOUD-SPEICHERUNG PLATZSPAREND (JSONBin Free-Plan: max. 100 KB) ---
# Für die Cloud werden leere Standardfelder weggelassen und ohne Leerzeichen gespeichert.
# Beim Laden ergänzt lade_daten() diese Felder automatisch wieder; es gehen keine Daten verloren.
JSONBIN_LIMIT_KB = 100      # Größenlimit je Speicherplatz im JSONBin Free-Plan
CLOUD_KOMPRIMIEREN = True    # True = zusätzlich gepackt speichern (ca. 90 % kleiner), von Pascal am 17.12.2026 freigegeben
LEERE_SPIELER_FELDER = {"video_url": "", "video_notes": "", "completed_challenges": [], "solved_quizzes": [], "pin": "", "videos": [], "bonus_ep": []}

def bereite_cloud_daten(data):
    """Kopie der Daten ohne leere Standardfelder (nur für die Cloud)."""
    kopie = copy.deepcopy(data)
    for p in kopie.get("players", []):
        for feld, leer in LEERE_SPIELER_FELDER.items():
            if feld in p and p[feld] == leer:
                del p[feld]
        for t in p.get("training", []):
            if "note" in t and not t["note"]:
                del t["note"]
            if "siegerfoto" in t and not t["siegerfoto"]:
                del t["siegerfoto"]
    return kopie

def cloud_text(data):
    """Der Text, der tatsächlich an JSONBin geschickt wird."""
    text = json.dumps(bereite_cloud_daten(data), ensure_ascii=False, separators=(",", ":"))
    if CLOUD_KOMPRIMIEREN:
        gepackt = base64.b64encode(gzip.compress(text.encode("utf-8"))).decode("ascii")
        text = json.dumps({"_komprimiert": gepackt}, separators=(",", ":"))
    return text

def entpacke_cloud_daten(record):
    """Liest gepackte und ungepackte Cloud-Daten (alte Stände bleiben ladbar)."""
    if isinstance(record, dict) and "_komprimiert" in record:
        return json.loads(gzip.decompress(base64.b64decode(record["_komprimiert"])).decode("utf-8"))
    return record

def groessen_uebersicht(data):
    """Größe der Cloud-Daten gesamt und je Bereich in KB."""
    kompakt = bereite_cloud_daten(data)
    bereiche = {k: len(json.dumps(v, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) / 1024 for k, v in kompakt.items()}
    return len(cloud_text(data).encode("utf-8")) / 1024, bereiche

# --- DATEN-MANAGEMENT ---
def generiere_leere_daten():
    return {
        "players": [], 
        "exercises": [], 
        "challenge_pool": [],
        "active_challenge_id": None,
        "quiz_pool": [],
        "active_quiz_ids": [],
        "principles": [],
        "standards": []
    }
@st.cache_data(show_spinner=False)
def lade_daten():
    data = None
    local_data = None
    
    jsonbin_key = get_secret_value("JSONBIN_KEY", "")
    jsonbin_id = get_secret_value("JSONBIN_ID", "")
    
    # 1. Priorität: Aus der Cloud (JSONBin) laden, falls konfiguriert
    if jsonbin_key and jsonbin_id:
        try:
            url = f"https://api.jsonbin.io/v3/b/{jsonbin_id}/latest"
            headers = {"X-Master-Key": jsonbin_key}
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                data = entpacke_cloud_daten(response.json().get("record"))
        except Exception as e:
            print(f"Fehler beim Laden von JSONBin: {e}")

    # 2. Priorität: Lokale SQLite (falls Cloud ausfällt oder nicht eingerichtet ist)
    if data is None:
        try:
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            c.execute('SELECT data FROM store WHERE id="main"')
            row = c.fetchone()
            conn.close()
            if row:
                local_data = json.loads(row[0])
        except Exception:
            local_data = None

    if data is None or not isinstance(data, dict):
        if local_data:
            data = local_data
        else:
            data = generiere_leere_daten()

    if local_data and isinstance(local_data, dict):
        local_p = local_data.get("principles", [])
        cloud_p = data.get("principles", [])
        if len(local_p) > len(cloud_p):
            data["principles"] = local_p

    if "players" not in data: data["players"] = []
    if "exercises" not in data: data["exercises"] = []
    if "principles" not in data: data["principles"] = []
    if "standards" not in data: data["standards"] = []
    if "termine" not in data or not isinstance(data["termine"], list): data["termine"] = []

    for pr in data.get("principles", []):
        if "positions" not in pr or not isinstance(pr["positions"], list):
            pr["positions"] = ["Alle"]

    if "challenge_pool" not in data or not data["challenge_pool"]: data["challenge_pool"] = []
    if "active_challenge_ids" not in data: 
        alt_id = data.get("active_challenge_id")
        data["active_challenge_ids"] = [alt_id] if alt_id is not None else []
        
    if "quiz_pool" not in data or not data["quiz_pool"]: data["quiz_pool"] = []
    if "active_quiz_ids" not in data: 
        data["active_quiz_ids"] = [q["id"] for q in data["quiz_pool"][:2]] if data["quiz_pool"] else []

    if "formation_presets" not in data:
        data["formation_presets"] = {
            "Standard (5+1)": {
                "def_b": ["LIV", "RIV"], "mid_b": ["LZM", "RZM"], "att_b": ["MS"],
                "def_g": ["LIV", "RIV"], "mid_g": ["LZM", "RZM"], "att_g": ["MS"]
            }
        }

    for p in data.get("players", []):
        if "role" not in p: p["role"] = "Spieler"
        if "number" not in p: p["number"] = ""
        if "foot" not in p: p["foot"] = "Rechts"
        if "positions" not in p: p["positions"] = ["ZM"]
        if "pin" not in p: p["pin"] = ""
        if "video_url" not in p: p["video_url"] = ""
        if "video_notes" not in p: p["video_notes"] = ""
        if "points" not in p: p["points"] = 0
        if "completed_challenges" not in p: p["completed_challenges"] = []
        if "solved_quizzes" not in p: p["solved_quizzes"] = []
        
        # --- Datenbereinigung: Doppelte Trainings-Einträge durch falsches Datumsformat verschmelzen ---
        if "training" in p:
            cleaned_training = {}
            for t in p["training"]:
                raw_date = str(t.get("date", "")).strip()
                norm_date = raw_date
                if raw_date:
                    try:
                        if "." in raw_date:
                            from datetime import datetime
                            norm_date = datetime.strptime(raw_date, "%d.%m.%Y").strftime("%Y-%m-%d")
                        elif len(raw_date) == 10 and raw_date[2] == "-":
                            from datetime import datetime
                            norm_date = datetime.strptime(raw_date, "%d-%m-%Y").strftime("%Y-%m-%d")
                    except ValueError:
                        pass
                
                t_type = str(t.get("type", "")).strip()
                key = (norm_date, t_type)
                
                if key not in cleaned_training:
                    cleaned_training[key] = {"date": norm_date, "type": t_type, "present": t.get("present", False), "note": t.get("note", "")}
                    if t.get("siegerfoto"):
                        cleaned_training[key]["siegerfoto"] = True
                else:
                    # Siegerfoto-Vermerk bei Duplikaten behalten
                    if t.get("siegerfoto"):
                        cleaned_training[key]["siegerfoto"] = True
                    # Falls bei einem Duplikat Anwesenheit hinterlegt war, behalten wir diese
                    if t.get("present"):
                        cleaned_training[key]["present"] = True
                    
                    # Notizen aus beiden Einträgen zusammenführen, ohne sie zu doppeln
                    existing_note = cleaned_training[key].get("note", "")
                    new_note = t.get("note", "")
                    if new_note and new_note not in existing_note:
                        cleaned_training[key]["note"] = (existing_note + " | " + new_note).strip(" | ")
            
            p["training"] = list(cleaned_training.values())
        # -----------------------------------------------------------------------------------------------

        if p["role"] == "Spieler" and "base_pac" not in p:
            pos_main = p["positions"][0] if p["positions"] else "ZM"
            if pos_main in ["TW"]: p["base_pac"], p["base_sho"], p["base_pas"], p["base_dri"], p["base_def"], p["base_phy"] = 62, 30, 60, 58, 85, 60
            elif pos_main in ["IV", "LV", "RV"]: p["base_pac"], p["base_sho"], p["base_pas"], p["base_dri"], p["base_def"], p["base_phy"] = 74, 45, 62, 66, 84, 75
            elif pos_main in ["ZDM", "ZM", "ZOM", "LM", "RM"]: p["base_pac"], p["base_sho"], p["base_pas"], p["base_dri"], p["base_def"], p["base_phy"] = 77, 65, 75, 81, 70, 68
            else: p["base_pac"], p["base_sho"], p["base_pas"], p["base_dri"], p["base_def"], p["base_phy"] = 88, 78, 64, 84, 38, 70
    return data

# --- CLOUD BACKGROUND WORKER ---
def _cloud_sync_worker(payload_str, url):
    try:
        requests.post(url, data=payload_str, headers={"Content-Type": "text/plain"}, timeout=15)
    except Exception as e:
        print(f"Hintergrund-Speicherfehler Cloud: {e}")

# --- TERMINE & ZU-/ABSAGEN (Hilfsfunktionen) ---
# Neuer Datenbereich data["termine"] (von Pascal am 23.12.2026 freigegeben). Bestehende Daten bleiben unverändert.
# Standard: Jeder nominierte Spieler ist dabei, bis er aktiv absagt.
# Aufbau eines Termins:
#   id, art ("Training"/"Spiel"/"Event"), titel (nur bei Events, z. B. "Teamabend"), datum (JJJJ-MM-TT), beginn, ende, treffen (HH:MM), ort, notiz,
#   gegner, heim (True/False), spielart, serie_id, ausgefallen (True/False),
#   nicht_nominiert [Spieler-IDs], unentschuldigt [Spieler-IDs],
#   antworten {Spieler-ID: {"status": "zu"/"vielleicht"/"ab", "grund": "" (Kommentar des Spielers), "zeit": "JJJJ-MM-TTTHH:MM:SS"}},
#   anwesenheit_uebernommen (True/False),
#   frist_stunden (bis wie viele Stunden vor Beginn Spieler selbst zu-/absagen können, 0 = bis Beginn)
# Events (z. B. Teamabend) landen in der Anwesenheit unter diesem Typ und zählen standardmäßig nicht zur Beteiligung
EVENT_TYP_APP = "Teamevent"

def zaehlt_standardmaessig(typ):
    return str(typ or "") != EVENT_TYP_APP

WOCHENTAGE_KURZ = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
WOCHENTAGE_LANG = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]

def jetzt_hamburg():
    """Aktuelle Uhrzeit in deutscher Zeit (der Server der App läuft oft auf UTC)."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Berlin")).replace(tzinfo=None)
    except Exception:
        return datetime.now()

def termin_beginn(termin):
    d = termin_datum(termin)
    if not d:
        return None
    try:
        return datetime.combine(d, datetime.strptime(termin.get("beginn") or "00:00", "%H:%M").time())
    except ValueError:
        return datetime.combine(d, datetime.min.time())

FRIST_OPTIONEN = {0: "bis Terminbeginn", 1: "1 Stunde vorher", 2: "2 Stunden vorher", 3: "3 Stunden vorher",
                  6: "6 Stunden vorher", 12: "12 Stunden vorher", 24: "1 Tag vorher", 48: "2 Tage vorher", 72: "3 Tage vorher"}

def termin_frist(termin):
    """Zeitpunkt, bis zu dem Spieler selbst zu- und absagen können."""
    b = termin_beginn(termin)
    if not b:
        return None
    try:
        stunden = int(termin.get("frist_stunden", 0) or 0)
    except (TypeError, ValueError):
        stunden = 0
    return b - timedelta(hours=stunden)

def frist_abgelaufen(termin):
    f = termin_frist(termin)
    return bool(f) and f <= jetzt_hamburg()

def frist_text(termin):
    f = termin_frist(termin)
    return f"{WOCHENTAGE_KURZ[f.weekday()]} {f.strftime('%d.%m.')} {f.strftime('%H:%M')} Uhr" if f else ""

def termin_hat_begonnen(termin):
    b = termin_beginn(termin)
    return bool(b) and b <= jetzt_hamburg()

def neue_termin_id():
    return os.urandom(5).hex()

def termin_datum(termin):
    try:
        return datetime.strptime(termin.get("datum", ""), "%Y-%m-%d").date()
    except ValueError:
        return None

def termin_titel(termin):
    if termin.get("art") == "Spiel":
        gegner = termin.get("gegner") or "Gegner offen"
        ort_art = "Heim" if termin.get("heim", True) else "Auswärts"
        return f"⚽ {termin.get('spielart', 'Spiel')} gegen {gegner} ({ort_art})"
    if termin.get("art") == "Event":
        return f"🎉 {termin.get('titel') or 'Teamevent'}"
    return "🏃‍♂️ Training"

def termin_kurztext(termin):
    d = termin_datum(termin)
    tag = f"{WOCHENTAGE_KURZ[d.weekday()]} {d.strftime('%d.%m.%Y')}" if d else termin.get("datum", "")
    zeit = termin.get("beginn", "")
    return f"{tag} {zeit} · {termin_titel(termin)}".strip()

def spieler_status(termin, spieler_id):
    """'nicht_nominiert', 'unentschuldigt', 'ab', 'vielleicht' oder 'zu' (Standard: dabei)."""
    sid = str(spieler_id)
    if sid in termin.get("nicht_nominiert", []):
        return "nicht_nominiert"
    if sid in termin.get("unentschuldigt", []):
        return "unentschuldigt"
    antwort_status = termin.get("antworten", {}).get(sid, {}).get("status")
    if antwort_status in ("ab", "vielleicht"):
        return antwort_status
    return "zu"

# Wie „Vielleicht“ in der Live-Beteiligung zählt: True = als anwesend, False = als nicht anwesend
VIELLEICHT_ZAEHLT_ALS_DABEI = False  # von Pascal am 23.12.2026 so festgelegt

def spieler_kommentar(termin, spieler_id):
    return termin.get("antworten", {}).get(str(spieler_id), {}).get("grund", "")

def setze_antwort(termin, spieler_id, status, grund=""):
    termin.setdefault("antworten", {})[str(spieler_id)] = {
        "status": status,
        "grund": str(grund or "").strip(),
        "zeit": datetime.now().isoformat(timespec="seconds"),
    }

def fuehre_termin_antworten_zusammen(data):
    """Übernimmt neuere Zu-/Absagen aus dem zuletzt gespeicherten Stand.
    So überschreibt niemand (z. B. der Trainer mit einem älteren Stand) die Antwort eines anderen."""
    try:
        _c = sqlite3.connect(DB_FILE)
        _row = _c.execute('SELECT data FROM store WHERE id="main"').fetchone()
        _c.close()
        if not _row:
            return
        gespeichert = json.loads(_row[0])
    except Exception:
        return
    gespeicherte_termine = {t.get("id"): t for t in gespeichert.get("termine", []) if isinstance(t, dict)}
    for termin in data.get("termine", []):
        alt = gespeicherte_termine.get(termin.get("id"))
        if not alt:
            continue
        antworten = termin.setdefault("antworten", {})
        for sid, eintrag in alt.get("antworten", {}).items():
            if not isinstance(eintrag, dict):
                continue
            eigener = antworten.get(sid)
            if not eigener or str(eintrag.get("zeit", "")) > str(eigener.get("zeit", "")):
                antworten[sid] = eintrag

def vorgeschlagener_statistik_typ(termin, spieler_liste):
    """Typ-Name für die Anwesenheit, passend zu vorhandenen Einträgen (z. B. aus SpielerPlus)."""
    vorhandene = sorted({str(e.get("type", "")).strip() for sp in spieler_liste for e in sp.get("training", []) if str(e.get("type", "")).strip()})
    if termin.get("art") == "Training":
        passend = [x for x in vorhandene if x.lower() == "training"]
        return passend[0] if passend else "training", vorhandene
    if termin.get("art") == "Spiel":
        passend = [x for x in vorhandene if x.lower() in ("spiel", "match", "spieltag", "game", "spiele")]
        return passend[0] if passend else "spiel", vorhandene
    return EVENT_TYP_APP, vorhandene

def uebernehme_anwesenheit(termin, spieler_liste, eintrag_typ, nur_fehlende=False):
    """Schreibt Dabei/Abgesagt/Unentschuldigt eines Termins in die Anwesenheit der Spieler. Gibt die Anzahl zurück.
    nur_fehlende=True: vorhandene Einträge (z. B. aus einem SpielerPlus-Import) bleiben unangetastet."""
    anzahl = 0
    for sp in spieler_liste:
        sid = str(sp.get("id"))
        s = spieler_status(termin, sid)
        if s == "nicht_nominiert":
            continue
        vermerk = ""
        g = spieler_kommentar(termin, sid)
        if s == "ab":
            vermerk = "Abgesagt" + (f": {g}" if g else "")
        elif s == "vielleicht":
            vermerk = "Vielleicht" + (f": {g}" if g else "")
        elif s == "unentschuldigt":
            vermerk = "Unentschuldigt"
        anwesend = s == "zu" or (s == "vielleicht" and VIELLEICHT_ZAEHLT_ALS_DABEI)
        sp.setdefault("training", [])
        vorhanden = next((e for e in sp["training"] if normalisiere_datum(e.get("date")) == termin["datum"] and str(e.get("type", "")).strip().lower() == eintrag_typ.lower()), None)
        if vorhanden and nur_fehlende:
            continue
        if vorhanden:
            vorhanden["present"] = anwesend
            if vermerk:
                vorhanden["note"] = vermerk
            elif str(vorhanden.get("note", "")).startswith(("Abgesagt", "Unentschuldigt", "Vielleicht")):
                vorhanden["note"] = ""
        else:
            neuer = {"date": termin["datum"], "type": eintrag_typ, "present": anwesend}
            if vermerk:
                neuer["note"] = vermerk
            sp["training"].append(neuer)
        anzahl += 1
    termin["anwesenheit_uebernommen"] = True
    return anzahl

def automatische_anwesenheit(data, spieler_liste):
    """Übernimmt Trainings und Spiele automatisch, sobald sie begonnen haben (Events nicht). Gibt die Anzahl Termine zurück.
    Schon vorhandene Einträge (z. B. aus SpielerPlus) haben Vorrang und werden nicht überschrieben."""
    erledigt = 0
    for termin in data.get("termine", []):
        if (termin_hat_begonnen(termin) and termin.get("art") in ("Training", "Spiel")
                and not termin.get("ausgefallen") and not termin.get("anwesenheit_uebernommen")):
            typ, _ = vorgeschlagener_statistik_typ(termin, spieler_liste)
            uebernehme_anwesenheit(termin, spieler_liste, typ, nur_fehlende=True)
            erledigt += 1
    return erledigt

def ics_text(wert):
    return str(wert or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

def ics_falten(zeile):
    """Kalenderzeilen dürfen höchstens 75 Bytes lang sein."""
    roh = zeile.encode("utf-8")
    if len(roh) <= 75:
        return zeile
    teile, aktuell = [], ""
    for zeichen in zeile:
        grenze = 75 if not teile else 74
        if len((aktuell + zeichen).encode("utf-8")) > grenze:
            teile.append(aktuell)
            aktuell = zeichen
        else:
            aktuell += zeichen
    teile.append(aktuell)
    return "\r\n ".join(teile)

def erstelle_ics(termine, kalender_name="FC Alsterbrüder U13"):
    zeilen = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//FC Alsterbrueder//Termine//DE",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH", f"X-WR-CALNAME:{ics_text(kalender_name)}",
        "X-WR-TIMEZONE:Europe/Berlin",
        "BEGIN:VTIMEZONE", "TZID:Europe/Berlin",
        "BEGIN:DAYLIGHT", "TZOFFSETFROM:+0100", "TZOFFSETTO:+0200", "TZNAME:CEST",
        "DTSTART:19700329T020000", "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU", "END:DAYLIGHT",
        "BEGIN:STANDARD", "TZOFFSETFROM:+0200", "TZOFFSETTO:+0100", "TZNAME:CET",
        "DTSTART:19701025T030000", "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU", "END:STANDARD",
        "END:VTIMEZONE",
    ]
    stempel = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for t in termine:
        d = termin_datum(t)
        if not d:
            continue
        try:
            start = datetime.combine(d, datetime.strptime(t.get("beginn") or "00:00", "%H:%M").time())
        except ValueError:
            start = datetime.combine(d, datetime.min.time())
        try:
            ende = datetime.combine(d, datetime.strptime(t.get("ende") or "", "%H:%M").time())
            if ende <= start:
                ende = start + timedelta(minutes=90)
        except ValueError:
            ende = start + timedelta(minutes=90)
        titel = termin_titel(t).split(" ", 1)[1] if " " in termin_titel(t) else termin_titel(t)
        if t.get("ausgefallen"):
            titel = "ABGESAGT: " + titel
        beschreibung = []
        if t.get("treffen"):
            beschreibung.append(f"Treffen: {t['treffen']} Uhr")
        if t.get("notiz"):
            beschreibung.append(t["notiz"])
        zeilen += [
            "BEGIN:VEVENT",
            f"UID:{t.get('id')}@fc-alsterbrueder",
            f"DTSTAMP:{stempel}",
            f"DTSTART;TZID=Europe/Berlin:{start.strftime('%Y%m%dT%H%M%S')}",
            f"DTEND;TZID=Europe/Berlin:{ende.strftime('%Y%m%dT%H%M%S')}",
            f"SUMMARY:{ics_text('FCA ' + titel)}",
        ]
        if t.get("ort"):
            zeilen.append(f"LOCATION:{ics_text(t['ort'])}")
        if beschreibung:
            zeilen.append(f"DESCRIPTION:{ics_text(chr(10).join(beschreibung))}")
        zeilen.append("STATUS:CANCELLED" if t.get("ausgefallen") else "STATUS:CONFIRMED")
        zeilen.append("END:VEVENT")
    zeilen.append("END:VCALENDAR")
    return "\r\n".join(ics_falten(z) for z in zeilen) + "\r\n"

# --- PFEILSCHNELLE SPEICHERFUNKTION ---
def speichere_daten(data):
    # Schutz: niemals eine leere Spielerliste über vorhandene Daten schreiben
    if not data.get("players"):
        try:
            _c = sqlite3.connect(DB_FILE)
            _row = _c.execute('SELECT data FROM store WHERE id="main"').fetchone()
            _c.close()
            if _row and json.loads(_row[0]).get("players"):
                st.error("❌ Speichern abgebrochen: Die Spielerliste ist leer, in der Datenbank sind aber Spieler gespeichert. Bitte lade die Seite neu.")
                return False
        except Exception:
            pass

    # Neuere Zu-/Absagen anderer Nutzer nicht überschreiben
    fuehre_termin_antworten_zusammen(data)

    lade_daten.clear()
    berechne_statistiken.clear()

    st.session_state.data = data
    payload_str = json.dumps(data, ensure_ascii=False)
    
    jsonbin_key = get_secret_value("JSONBIN_KEY", "")
    jsonbin_id = get_secret_value("JSONBIN_ID", "")
    
    # 1. Cloud-Speicherung (JSONBin)
    ergebnis_cloud_ok = True
    if jsonbin_key and jsonbin_id:
        # Direkt speichern (nicht im Hintergrund), damit ein Fehler sichtbar gemeldet werden kann
        cloud_fehler = None
        cloud_body = cloud_text(data).encode("utf-8")
        groesse_kb = len(cloud_body) / 1024
        try:
            antwort = requests.put(
                f"https://api.jsonbin.io/v3/b/{jsonbin_id}",
                data=cloud_body,
                headers={"X-Master-Key": jsonbin_key, "Content-Type": "application/json"},
                timeout=8,
            )
            if antwort.status_code != 200:
                # Die Begründung von JSONBin mit anzeigen (z. B. Größenlimit oder aufgebrauchte Anfragen)
                try:
                    jsonbin_text = str(antwort.json().get("message", "")).strip()
                except Exception:
                    jsonbin_text = antwort.text[:200].strip()
                cloud_fehler = f"Code {antwort.status_code}" + (f": {jsonbin_text}" if jsonbin_text else "")
                cloud_fehler += f" | Datengröße: {groesse_kb:.0f} KB"
        except Exception as e:
            cloud_fehler = f"nicht erreichbar ({type(e).__name__})"

        if cloud_fehler:
            # Meldung merken, damit sie auch nach dem Neuladen der Seite sichtbar bleibt
            st.session_state["cloud_speicherfehler"] = (
                f"{datetime.now().strftime('%H:%M')} Uhr: Cloud-Speicherung fehlgeschlagen ({cloud_fehler}). "
                "Die Daten sind nur lokal gesichert und gehen beim nächsten Neustart der App verloren. "
                + ("JSONBin lehnt das Speichern ab: Meist ist das Größenlimit (Free-Plan: 100 KB) überschritten "
                   "oder die Anfragen des Plans sind aufgebraucht. Details siehe Meldung in Klammern."
                   if "Code 403" in cloud_fehler else
                   "Bitte prüfe die Internetverbindung und speichere erneut.")
            )
            ergebnis_cloud_ok = False
            st.warning("⚠️ " + st.session_state["cloud_speicherfehler"])
        else:
            st.session_state.pop("cloud_speicherfehler", None)

    # 2. Lokales Backup (SQLite & File) - zur Sicherheit weiterhin aktiv
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute('REPLACE INTO store (id, data) VALUES ("main", ?)', (payload_str,))
        conn.commit()
        conn.close()
        
        os.makedirs(BACKUP_ORDNER, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(BACKUP_ORDNER, f"alsterbrueder_backup_{timestamp}.json")
        with open(backup_path, "w", encoding="utf-8") as f:
            f.write(payload_str)
        # Nur die letzten 30 Sicherungen behalten
        alte_backups = sorted(f for f in os.listdir(BACKUP_ORDNER) if f.startswith("alsterbrueder_backup_") and f.endswith(".json"))
        for datei in alte_backups[:-30]:
            os.remove(os.path.join(BACKUP_ORDNER, datei))
            
    except Exception as e:
        st.error(f"❌ lokaler Speicherfehler (SQLite): {e}")

    if API_URL:
        threading.Thread(target=_cloud_sync_worker, args=(payload_str, API_URL), daemon=True).start()
        
    return ergebnis_cloud_ok

# --- INITIALISIERUNG DER SPEICHERRÄUME ---
if "data" not in st.session_state: st.session_state.data = lade_daten()
if "zuweisungen" not in st.session_state: st.session_state.zuweisungen = {}

nur_spieler = [p for p in st.session_state.data["players"] if p.get("role", "Spieler") == "Spieler"]

gemini_key = get_background_gemini_key()

# --- STATUS-PRÜFUNGEN (5 Minuten zwischengespeichert, damit nicht jeder Klick eine Webabfrage auslöst) ---
@st.cache_data(ttl=300, show_spinner=False)
def pruefe_gemini_key(key):
    try:
        r = requests.get(
            "https://generativelanguage.googleapis.com/v1beta/models",
            headers={"x-goog-api-key": key},
            timeout=4,
        )
        return r.status_code
    except requests.exceptions.RequestException:
        return None

@st.cache_data(ttl=300, show_spinner=False)
def pruefe_jsonbin(key, bin_id):
    try:
        r = requests.get(
            f"https://api.jsonbin.io/v3/b/{bin_id}/latest",
            headers={"X-Master-Key": key},
            timeout=4,
        )
        return r.status_code
    except requests.exceptions.RequestException:
        return None

# --- LÖSCHSCHUTZ: Zweistufiges Löschen (erst Button, dann "Ja, löschen") ---
def bestaetige_loeschen(button_key, button_label, container=None):
    ziel = container if container is not None else st
    if st.session_state.get("loesch_offen") != button_key:
        if ziel.button(button_label, key=button_key):
            st.session_state["loesch_offen"] = button_key
            st.rerun()
        return False
    ziel.warning("Wirklich löschen? Das kann nicht rückgängig gemacht werden.")
    if ziel.button("✅ Ja, löschen", key=f"{button_key}_ja", type="primary"):
        st.session_state.pop("loesch_offen", None)
        return True
    if ziel.button("Abbrechen", key=f"{button_key}_nein"):
        st.session_state.pop("loesch_offen", None)
        st.rerun()
    return False

# --- PIN-SPERRE: gemeinsamer Zähler für Fehlversuche (bleibt bis zum Neustart der App erhalten) ---
@st.cache_resource
def pin_sperren():
    return {}

# --- ANGEMELDET BLEIBEN (signiertes Cookie im Browser, 30 Tage) ---
# Das Cookie enthält Rolle, Spieler-ID, Ablaufdatum und einen Fingerabdruck und ist mit einem
# geheimen Schlüssel signiert. Es steht nie in der Internetadresse.
# Ändert sich das Trainer-Passwort (bzw. die PIN eines Spielers), werden alte Cookies ungültig.
LOGIN_GUELTIG_TAGE = 30
COOKIE_TRAINER = "fca_trainer"
COOKIE_SPIELER = "fca_spieler"

def _login_schluessel():
    basis = get_secret_value("LOGIN_SECRET", "") + "|" + get_secret_value("TRAINER_PASSWORD", "")
    return hashlib.sha256(("fca-login|" + basis).encode("utf-8")).digest()

def erstelle_login_token(rolle, kennung, fingerabdruck=""):
    ablauf = int((datetime.now() + timedelta(days=LOGIN_GUELTIG_TAGE)).timestamp())
    inhalt = f"{rolle}|{kennung}|{ablauf}|{fingerabdruck}"
    signatur = hmac.new(_login_schluessel(), inhalt.encode("utf-8"), hashlib.sha256).hexdigest()
    return base64.urlsafe_b64encode(inhalt.encode("utf-8")).decode("ascii").rstrip("=") + "." + signatur

def pruefe_login_token(token, rolle):
    """Gibt (kennung, fingerabdruck) zurück, wenn das Cookie echt, passend und nicht abgelaufen ist."""
    try:
        teil, signatur = str(token).split(".", 1)
        inhalt = base64.urlsafe_b64decode(teil + "=" * (-len(teil) % 4)).decode("utf-8")
        erwartet = hmac.new(_login_schluessel(), inhalt.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(erwartet, signatur):
            return None
        t_rolle, kennung, ablauf, fingerabdruck = inhalt.split("|", 3)
        if t_rolle != rolle or int(ablauf) < datetime.now().timestamp():
            return None
        return kennung, fingerabdruck
    except Exception:
        return None

def pin_fingerabdruck(pin):
    return hashlib.sha256(str(pin or "").encode("utf-8")).hexdigest()[:16]

# Streamlit Community Cloud filtert eigene Cookies heraus, bevor sie beim Server ankommen.
# Deshalb liest ein kleines unsichtbares Skript die Cookies direkt im Browser und
# schickt sie an die App zurück. Lokal funktioniert zusätzlich der direkte Weg.
_COOKIE_LESER_JS = """
export default function(component) {
    const { data, setStateValue } = component;
    const namen = (data && data.namen) || [];
    const bekannt = (data && data.bekannt) || {};
    const werte = {};
    document.cookie.split(";").forEach(function (teil) {
        const pos = teil.indexOf("=");
        if (pos < 0) { return; }
        const name = teil.slice(0, pos).trim();
        if (namen.indexOf(name) >= 0) {
            try { werte[name] = decodeURIComponent(teil.slice(pos + 1).trim()); }
            catch (e) { werte[name] = teil.slice(pos + 1).trim(); }
        }
    });
    if (JSON.stringify(werte) !== JSON.stringify(bekannt)) {
        setStateValue("werte", werte);
    }
}
"""
_cookie_leser = None
try:
    _cookie_leser = st.components.v2.component("fca_cookie_leser", js=_COOKIE_LESER_JS)
except Exception:
    _cookie_leser = None

def browser_cookies_einlesen():
    """Liest die Login-Cookies im Browser aus (einmal pro Seitenaufruf, unsichtbar)."""
    if _cookie_leser is None:
        return
    bekannt = st.session_state.get("_browser_cookies") or {}
    try:
        ergebnis = _cookie_leser(
            key="fca_cookie_leser",
            data={"namen": [COOKIE_TRAINER, COOKIE_SPIELER], "bekannt": bekannt},
            default={"werte": {}},
            on_werte_change=lambda: None,
            height=0,
        )
        werte = ergebnis.get("werte") if hasattr(ergebnis, "get") else getattr(ergebnis, "werte", None)
        if isinstance(werte, dict):
            st.session_state["_browser_cookies"] = {str(k): str(v) for k, v in werte.items()}
    except Exception:
        pass

def lies_cookie(name):
    if st.session_state.get(f"abgemeldet_{name}"):
        return ""
    # 1. Gerade in dieser Sitzung gesetztes Cookie
    selbst_gesetzt = st.session_state.get("_cookie_selbst_gesetzt", {})
    if name in selbst_gesetzt:
        return selbst_gesetzt[name]
    # 2. Direkt vom Server gelesen (klappt lokal)
    try:
        wert = st.context.cookies.get(name, "") or ""
    except Exception:
        wert = ""
    if wert:
        return wert
    # 3. Im Browser ausgelesen (klappt auch auf Streamlit Community Cloud)
    return (st.session_state.get("_browser_cookies") or {}).get(name, "") or ""

def schreibe_cookie(name, wert, max_alter_sekunden):
    """Setzt oder löscht ein Cookie im Browser (unsichtbar, per kleinem Skript)."""
    st.session_state.setdefault("_cookie_selbst_gesetzt", {})[name] = wert if max_alter_sekunden > 0 else ""
    zeige_html(f"""<script>
    (function() {{
        var ziel = document;
        try {{ if (window.parent && window.parent.document) {{ ziel = window.parent.document; }} }} catch (e) {{}}
        var sicher = "";
        try {{ if (window.parent.location.protocol === "https:") {{ sicher = "; secure"; }} }} catch (e) {{}}
        ziel.cookie = "{name}=" + {json.dumps(wert)} + "; path=/; max-age={int(max_alter_sekunden)}; samesite=lax" + sicher;
    }})();
    </script>""", height=1)

def _abmelden_trainer():
    st.session_state["trainer_auth"] = ""
    st.session_state[f"abgemeldet_{COOKIE_TRAINER}"] = True
    st.session_state[f"cookie_loeschen_{COOKIE_TRAINER}"] = True
    st.session_state.pop("trainer_cookie_gesetzt", None)

def _abmelden_spieler():
    st.session_state["player_pin_login"] = ""
    st.session_state["player_select_login"] = "-- Bitte wählen --"
    st.session_state[f"abgemeldet_{COOKIE_SPIELER}"] = True
    st.session_state[f"cookie_loeschen_{COOKIE_SPIELER}"] = True
    st.session_state.pop("spieler_cookie_gesetzt", None)

# --- SIDEBAR: PASSWORT-SCHUTZ & PERSISTENTER SPIELER LOGIN ---
with st.sidebar:
    st.markdown("### Trainer-Bereich")
    # Kein Ersatz-Passwort im Code: Fehlt TRAINER_PASSWORD in den Secrets, ist der Trainer-Modus gesperrt
    richtiges_passwort = get_secret_value("TRAINER_PASSWORD", "")

    # Gespeicherte Anmeldungen aus dem Browser holen
    browser_cookies_einlesen()

    # Cookie-Aufräumen nach dem Abmelden
    if st.session_state.pop(f"cookie_loeschen_{COOKIE_TRAINER}", False):
        schreibe_cookie(COOKIE_TRAINER, "", 0)

    # Gespeicherte Anmeldung ("Angemeldet bleiben") prüfen
    trainer_per_cookie = bool(richtiges_passwort) and pruefe_login_token(lies_cookie(COOKIE_TRAINER), "trainer") is not None

    trainer_merken = False
    if trainer_per_cookie:
        passwort_eingabe = ""
    else:
        passwort_eingabe = st.text_input(
            "Trainer-Passwort für Schreibrechte:", 
            type="password",
            key="trainer_auth"
        )
        trainer_merken = st.checkbox("Angemeldet bleiben (30 Tage)", key="trainer_merken",
                                     help="Nur auf deinem eigenen Gerät verwenden.")

    is_trainer = trainer_per_cookie or (bool(richtiges_passwort) and hmac.compare_digest(
        passwort_eingabe.encode("utf-8"), richtiges_passwort.encode("utf-8")
    ))
    if not richtiges_passwort:
        st.warning("⚠️ Kein TRAINER_PASSWORD in den Secrets hinterlegt. Der Trainer-Modus ist gesperrt.")

    if is_trainer and trainer_merken and not st.session_state.get("trainer_cookie_gesetzt"):
        schreibe_cookie(COOKIE_TRAINER, erstelle_login_token("trainer", "trainer"), LOGIN_GUELTIG_TAGE * 86400)
        st.session_state["trainer_cookie_gesetzt"] = True
        st.session_state.pop(f"abgemeldet_{COOKIE_TRAINER}", None)

    if is_trainer:
        st.button("🚪 Trainer abmelden", key="btn_trainer_abmelden", on_click=_abmelden_trainer, use_container_width=True)
    
    if is_trainer:
        st.success("👨‍🍳 Trainer-Modus aktiv")
        # Warnung, bevor die Cloud voll ist (JSONBin Free-Plan: 100 KB je Speicherplatz)
        if get_secret_value("JSONBIN_KEY", "") and get_secret_value("JSONBIN_ID", ""):
            _cloud_kb, _ = groessen_uebersicht(st.session_state.data)
            _cloud_prozent = _cloud_kb / JSONBIN_LIMIT_KB * 100
            if _cloud_prozent >= 95:
                st.error(f"☁️ Cloud fast voll: {_cloud_kb:.0f} von {JSONBIN_LIMIT_KB} KB ({_cloud_prozent:.0f} %). "
                         "Bald schlägt das Speichern fehl. Alte Daten sollten ausgelagert oder ein größerer Plan gewählt werden.")
            elif _cloud_prozent >= 80:
                st.warning(f"☁️ Cloud zu {_cloud_prozent:.0f} % voll ({_cloud_kb:.0f} von {JSONBIN_LIMIT_KB} KB). "
                           "Noch kein Problem, aber bitte im Blick behalten.")
        with st.expander("⚙️ Erweitere API & Cloud Einstellungen", expanded=False):
                gemini_key_input = st.text_input(
                    "🔑 Gemini API Key (Manuelle Eingabe):", 
                    value=gemini_key if gemini_key else "", 
                    type="password", 
                    key="gemini_key_input_neu"
                )
                if gemini_key_input:
                    gemini_key = gemini_key_input.strip()
                    
                # --- Live Status-Ampel für den API-Key ---
                if gemini_key:
                    key_status = pruefe_gemini_key(gemini_key)
                    if key_status == 200:
                        st.success("🟢 API-Key gültig & verbunden!")
                    elif key_status == 400:
                        st.error("🔴 Ungültiges Format (Leerzeichen?)")
                    elif key_status in (401, 403):
                        st.error("🔴 Key abgelehnt (Nicht autorisiert)")
                    elif key_status is None:
                        st.warning("⚪ Keine Internetverbindung")
                    else:
                        st.warning(f"🟡 Fehler (Code: {key_status})")
                else:
                    st.info("⚪ Kein API-Key hinterlegt")
                    
                # --- Status-Ampel für JSONBin (Cloud-Datenbank) ---
                st.markdown("---")
                st.markdown("**☁️ Cloud-Datenbank Status**")
                jsonbin_key_check = get_secret_value("JSONBIN_KEY", "")
                jsonbin_id_check = get_secret_value("JSONBIN_ID", "")
                
                if jsonbin_key_check and jsonbin_id_check:
                    bin_status = pruefe_jsonbin(jsonbin_key_check, jsonbin_id_check)
                    if bin_status == 200:
                        st.success("🟢 JSONBin sicher verbunden! (Kein Datenverlust)")
                    elif bin_status in (401, 403):
                        st.error("🔴 JSONBin-Key abgelehnt (Nicht autorisiert)")
                    elif bin_status == 404:
                        st.error("🔴 JSONBin-ID nicht gefunden")
                    elif bin_status is None:
                        st.warning("⚪ Keine Internetverbindung")
                    else:
                        st.warning(f"🟡 Fehler (Code: {bin_status})")
                    _groesse_kb, _bereiche = groessen_uebersicht(st.session_state.data)
                    _top = ", ".join(f"{k}: {v:.0f} KB" for k, v in sorted(_bereiche.items(), key=lambda x: -x[1])[:3])
                    st.progress(min(_groesse_kb / JSONBIN_LIMIT_KB, 1.0))
                    st.caption(f"📦 Cloud-Datengröße: {_groesse_kb:.0f} KB von {JSONBIN_LIMIT_KB} KB (Free-Plan). Größte Bereiche: {_top}")
                else:
                    st.warning("⚪ Lokaler Speicher aktiv (Nur temporär sicher!)")
    else:
        st.info("👪 Eltern-Modus aktiv")

    # Hinweis, falls das letzte Speichern in der Cloud fehlgeschlagen ist
    if st.session_state.get("cloud_speicherfehler"):
        st.error("☁️❌ " + st.session_state["cloud_speicherfehler"])
        
    st.markdown("---")
    st.markdown("### Spieler-Login")
    
    logged_in_player = None
    PIN_MAX_VERSUCHE = 5
    PIN_SPERRE_MINUTEN = 10
    if st.session_state.pop(f"cookie_loeschen_{COOKIE_SPIELER}", False):
        schreibe_cookie(COOKIE_SPIELER, "", 0)

    # Gespeicherte Spieler-Anmeldung prüfen (ungültig, sobald die PIN geändert wurde)
    spieler_per_cookie = None
    _sp_token = pruefe_login_token(lies_cookie(COOKIE_SPIELER), "spieler")
    if _sp_token:
        _kandidat = next((x for x in nur_spieler if str(x.get("id")) == _sp_token[0]), None)
        if _kandidat and _kandidat.get("pin") and hmac.compare_digest(pin_fingerabdruck(_kandidat["pin"]), _sp_token[1]):
            spieler_per_cookie = _kandidat

    if spieler_per_cookie:
        logged_in_player = spieler_per_cookie
        st.success(f"Hi {spieler_per_cookie['name']}! 👋")
        st.button("🚪 Spieler abmelden", key="btn_spieler_abmelden", on_click=_abmelden_spieler, use_container_width=True)
    elif nur_spieler:
        spieler_namen_liste = ["-- Bitte wählen --"] + sorted([sp["name"] for sp in nur_spieler])
        
        # Sicherer Login: Streamlit's "key" Parameter hält den Spieler in der internen Session
        gewaehlter_spieler_login = st.selectbox("Wer bist du?", spieler_namen_liste, key="player_select_login")
        eingabe_pin = st.text_input("Deine 4-stellige PIN:", type="password", key="player_pin_login")
        spieler_merken = st.checkbox("Angemeldet bleiben (30 Tage)", key="spieler_merken",
                                     help="Nicht auf geteilten Geräten (z. B. Familien-Tablet) verwenden.")
        
        if gewaehlter_spieler_login != "-- Bitte wählen --" and eingabe_pin:
            target_p = next((x for x in nur_spieler if x["name"] == gewaehlter_spieler_login), None)
            # PIN-Sperre: gilt für alle Besucher gemeinsam und auch nach dem Neuladen der Seite
            eintrag = pin_sperren().setdefault(gewaehlter_spieler_login, {"fehler": 0, "gesperrt_bis": None})
            jetzt = datetime.now()
            versuch = (gewaehlter_spieler_login, eingabe_pin.strip())

            if eintrag["gesperrt_bis"] and jetzt < eintrag["gesperrt_bis"]:
                rest = int((eintrag["gesperrt_bis"] - jetzt).total_seconds() // 60) + 1
                st.error(f"🔒 Zu viele falsche Versuche. Bitte in {rest} Minuten erneut probieren.")
            elif target_p and not target_p.get("pin"):
                st.warning("Für dich wurde noch keine PIN hinterlegt. Frage deinen Trainer!")
            elif target_p and pruefe_pin(target_p.get("pin"), eingabe_pin):
                eintrag["fehler"], eintrag["gesperrt_bis"] = 0, None
                logged_in_player = target_p
                st.success(f"Hi {gewaehlter_spieler_login}! 👋")
                if spieler_merken and ist_pin_verschluesselt(target_p.get("pin")) and not st.session_state.get("spieler_cookie_gesetzt"):
                    schreibe_cookie(COOKIE_SPIELER, erstelle_login_token("spieler", str(target_p.get("id")), pin_fingerabdruck(target_p["pin"])), LOGIN_GUELTIG_TAGE * 86400)
                    st.session_state["spieler_cookie_gesetzt"] = True
                    st.session_state.pop(f"abgemeldet_{COOKIE_SPIELER}", None)
                st.button("🚪 Spieler abmelden", key="btn_spieler_abmelden", on_click=_abmelden_spieler, use_container_width=True)
            else:
                # Jeder neue Versuch zählt nur einmal (nicht bei jedem Neuladen der Seite erneut)
                if st.session_state.get("letzter_pin_versuch") != versuch:
                    st.session_state["letzter_pin_versuch"] = versuch
                    eintrag["fehler"] += 1
                    if eintrag["fehler"] >= PIN_MAX_VERSUCHE:
                        eintrag["fehler"] = 0
                        eintrag["gesperrt_bis"] = jetzt + timedelta(minutes=PIN_SPERRE_MINUTEN)
                if eintrag["gesperrt_bis"] and jetzt < eintrag["gesperrt_bis"]:
                    st.error(f"🔒 Zu viele falsche Versuche. Bitte in {PIN_SPERRE_MINUTEN} Minuten erneut probieren.")
                else:
                    rest_versuche = PIN_MAX_VERSUCHE - eintrag["fehler"]
                    st.error(f"Falsche PIN! ❌ (noch {rest_versuche} {'Versuch' if rest_versuche == 1 else 'Versuche'})")

def normalisiere_datum(datum):
    """Bringt Datumsangaben (z. B. 15.11.2026 oder 2026-11-15) auf das Format JJJJ-MM-TT."""
    d = str(datum or "").strip().split(" ")[0]
    for fmt in ("%d.%m.%Y", "%d.%m.%y", "%d-%m-%Y", "%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(d, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return d[:10]

def ab_erstem_training(events):
    """Fairness für Neulinge: Termine VOR der ersten Anwesenheit eines Spielers werden nicht mitgezählt.
    War der Spieler noch nie anwesend, bleiben alle Termine (Beteiligung dann 0 %)."""
    anwesend_tage = [normalisiere_datum(t.get("date")) for t in events if t.get("present") and normalisiere_datum(t.get("date"))]
    if not anwesend_tage:
        return list(events)
    erster_tag = min(anwesend_tage)
    return [t for t in events if not normalisiere_datum(t.get("date")) or normalisiere_datum(t.get("date")) >= erster_tag]

@st.cache_data(show_spinner=False)
def berechne_statistiken(spieler, erlaubte_typen=None):
    alle_events = ab_erstem_training(spieler.get("training", []))
    if erlaubte_typen is not None: alle_events = [t for t in alle_events if t.get("type", "Training") in erlaubte_typen]
    else: alle_events = [t for t in alle_events if zaehlt_standardmaessig(t.get("type", "Training"))]
    gesamt_tr = len(alle_events)
    anwesend_tr = [t for t in alle_events if t["present"]]
    beteiligungs_quote = (len(anwesend_tr) / gesamt_tr * 100) if gesamt_tr > 0 else 0

    spiele = spieler.get("matches", [])
    tore_gesamt, vorlagen_gesamt, spiele_gesamt = 0, 0, 0
    for m in spiele:
        if m.get("played", True) and m.get("team", "Blau") in ["Blau", "Gelb", "Ersatz"]:
            spiele_gesamt += 1
            if "goals" in m: tore_gesamt += int(m["goals"])
            elif "goalsStr" in m:
                g_str = str(m["goalsStr"]).strip()
                if g_str: tore_gesamt += len(g_str.split(","))
            vorlagen_gesamt += int(m.get("assists", 0))

    # Spiele zählen: geloggte Spiele + SpielerPlus-Spiele (nur mit Zusage/Anwesenheit).
    # Ein Spiel am selben Tag zählt nur einmal, auch wenn es in beiden Quellen steht.
    def _tag(datum):
        d = str(datum).strip().split(" ")[0]
        try:
            if "." in d:
                return datetime.strptime(d, "%d.%m.%Y").strftime("%Y-%m-%d")
        except ValueError:
            pass
        return d[:10]

    SPIEL_WOERTER = ("spiel", "match", "game", "turnier", "liga", "pokal")
    spiel_tage = set()
    for i, m in enumerate(spiele):
        if m.get("played", True) and m.get("team", "Blau") in ["Blau", "Gelb", "Ersatz"]:
            spiel_tage.add(_tag(m.get("date", "")) or f"log_{i}")
    for t in spieler.get("training", []):
        typ = str(t.get("type", "")).lower()
        if t.get("present") and "training" not in typ and any(w in typ for w in SPIEL_WOERTER):
            spiel_tage.add(_tag(t.get("date", "")))
    spiele_gesamt = len(spiel_tage)

    nr_val = spieler.get("number", "")
    nr = int(nr_val) if str(nr_val).isdigit() else None
    club = "🥇 Gold-Club" if beteiligungs_quote >= 90 else ("🥈 Silber-Club" if beteiligungs_quote >= 75 else ("🥉 Bronze-Club" if beteiligungs_quote >= 50 else "-"))

    badges = []
    if beteiligungs_quote >= 85 and gesamt_tr >= 5: badges.append("🔥 Dauerbrenner")
    if tore_gesamt >= 5: badges.append("⚽ Tormaschine")
    if vorlagen_gesamt >= 5: badges.append("🅰️ Vorlagen-Gott")
    if (tore_gesamt + vorlagen_gesamt) >= 8: badges.append("🌟 Top-Scorer")
    if club == "🥇 Gold-Club": badges.append("👑 Beteiligungs-König")

    winner_pics = spieler.get("winner_pics_count", 0)

    # Sicherstellen, dass 'positions' existiert und alle Elemente reine Strings sind
    raw_pos = spieler.get("positions")
    if isinstance(raw_pos, list):
        sichere_positionen = [str(p) for p in raw_pos if p]
    else:
        sichere_positionen = []
        
    if not sichere_positionen:
        sichere_positionen = ["-"]

    return {
        "Nr.": nr, "Name": spieler.get("name", "Unbekannt"), "Positionen": ", ".join(sichere_positionen),
        "Beteiligung": round(beteiligungs_quote), "🏃‍♂️ Spiele": spiele_gesamt, "📸 Siegerfotos": winner_pics,
        "Meilenstein": club, "⚽ Tore": tore_gesamt, "🅰️ Vorlagen": vorlagen_gesamt, "🌟 Scorer": tore_gesamt + vorlagen_gesamt,
        "Badges": badges
    }

def generiere_duo_pitch_html(t_blau, b_blau_list, layout_blau, t_gelb, b_gelb_list, layout_gelb):
    html_code = f"""
    <style>
    .duo-container {{ display: flex; gap: 10px; justify-content: flex-start; align-items: flex-start; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; overflow-x: auto; padding: 10px 10px; flex-wrap: nowrap; -webkit-overflow-scrolling: touch; }}
    .team-section {{ display: flex; gap: 8px; align-items: flex-start; background: #ffffff; padding: 10px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); min-width: max-content; }}
    .team-title {{ font-size: 14px; font-weight: bold; margin-bottom: 8px; text-align: center; color: #1e293b; }}
    .field {{ width: 250px; height: 350px; background-color: #2e7d32; background-image: linear-gradient(#388e3c 50%, #2e7d32 50%); background-size: 100% 40px; border: 4px solid #ffffff; border-radius: 8px; position: relative; box-shadow: 0 4px 10px rgba(0,0,0,0.3); }}
    .field::before {{ content: ''; position: absolute; top: 50%; left: 0; width: 100%; height: 2px; background: rgba(255,255,255,0.5); }}
    .center-circle {{ position: absolute; top: 50%; left: 50%; width: 50px; height: 50px; border: 2px solid rgba(255,255,255,0.5); border-radius: 50%; transform: translate(-50%, -50%); }}
    .slot {{ position: absolute; width: 68px; height: 42px; border: 1px dashed rgba(255,255,255,0.35); border-radius: 5px; transform: translateX(-50%); display: flex; align-items: center; justify-content: center; }}
    .slot-label {{ position: absolute; top: -11px; width: 100%; text-align: center; font-size: 8.5px; color: rgba(255,255,255,0.6); font-weight: bold; text-shadow: 0 1px 2px rgba(0,0,0,0.8); }}
    .player {{ width: 64px; height: 38px; background: #FDC300; color: #312783; border: 1px solid #e0ad00; border-radius: 4px; font-size: 10px; font-weight: bold; text-align: center; display: flex; flex-direction: column; justify-content: center; align-items: center; cursor: move; box-shadow: 0 2px 4px rgba(0,0,0,0.25); padding: 1px; box-sizing: border-box; line-height: 1.1; }}
    .player .nr {{ font-size: 8px; color: #ffffff; background: #312783; padding: 0px 3px; border-radius: 2px; margin-bottom: 1px; }}
    .player .name-text {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; width: 100%; }}
    .bench {{ width: 110px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 6px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); height: 350px; box-sizing: border-box; display: flex; flex-direction: column; }}
    .bench-title {{ font-size: 11px; font-weight: bold; color: #64748b; text-align: center; margin-bottom: 8px; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; }}
    .bench-zone {{ flex: 1; display: flex; flex-direction: column; gap: 6px; overflow-y: auto; min-height: 100px; }}
    </style>
    <script>
    function allowDrop(ev) {{ ev.preventDefault(); }}
    function drag(ev) {{ ev.dataTransfer.setData("text", ev.target.id); }}
    function drop(ev) {{
        ev.preventDefault();
        var data = ev.dataTransfer.getData("text");
        var draggedEl = document.getElementById(data);
        if (!draggedEl) return;
        
        var sourceParent = draggedEl.parentNode;
        var target = ev.target;
        
        // Prüfen, ob das Ziel ein anderer Spieler ist
        var targetPlayer = target.closest('.player');
        
        if (targetPlayer && targetPlayer !== draggedEl) {{
            // Plätze tauschen
            var targetParent = targetPlayer.parentNode;
            sourceParent.appendChild(targetPlayer);
            targetParent.appendChild(draggedEl);
        }} else {{
            // In einen leeren Bereich ablegen
            var dropZone = target.closest('.slot') || target.closest('.bench-zone');
            if (dropZone) {{
                dropZone.appendChild(draggedEl);
            }}
        }}
    }}
    </script>
    <div class="duo-container">
        <!-- TEAM BLAU -->
        <div class="team-section">
            <div>
                <div class="team-title">🔵 Team Blau</div>
                <div class="field">
                    <div class="center-circle"></div>
    """
    for s in layout_blau:
        html_code += f'<div class="slot" style="left: {s["x"]}%; top: {s["y"]}%;" ondragover="allowDrop(event)" ondrop="drop(event)"><span class="slot-label">{s["name"]}</span>{t_blau.get(s["id"], "")}</div>\n'
        
    html_code += f"""
                </div>
            </div>
            <div class="bench">
                <div class="bench-title">🔄 Ersatz Blau</div>
                <div class="bench-zone" ondragover="allowDrop(event)" ondrop="drop(event)">{b_blau_list}</div>
            </div>
        </div>

        <!-- TEAM GELB -->
        <div class="team-section">
            <div>
                <div class="team-title">🟡 Team Gelb</div>
                <div class="field">
                    <div class="center-circle"></div>
    """
    for s in layout_gelb:
        html_code += f'<div class="slot" style="left: {s["x"]}%; top: {s["y"]}%;" ondragover="allowDrop(event)" ondrop="drop(event)"><span class="slot-label">{s["name"]}</span>{t_gelb.get(s["id"], "")}</div>\n'
        
    html_code += f"""
                </div>
            </div>
            <div class="bench">
                <div class="bench-title">🔄 Ersatz Gelb</div>
                <div class="bench-zone" ondragover="allowDrop(event)" ondrop="drop(event)">{b_gelb_list}</div>
            </div>
        </div>
    </div>
    """
    return html_code

# Alte Klartext-PINs einmalig verschlüsseln und speichern (z. B. nach Update oder JSON-Import)
_klartext_pins = [p for p in st.session_state.data.get("players", []) if p.get("pin") and not ist_pin_verschluesselt(p.get("pin"))]
if _klartext_pins:
    for _p in _klartext_pins:
        _p["pin"] = verschluessele_pin(_p["pin"])
    speichere_daten(st.session_state.data)

# --- OPTIONALES ELTERN-PASSWORT ---
# Nur aktiv, wenn in den Secrets ELTERN_PASSWORT gesetzt ist. Trainer und angemeldete Spieler brauchen es nicht.
eltern_passwort = get_secret_value("ELTERN_PASSWORT", "")
if eltern_passwort and not is_trainer and not logged_in_player:
    st.subheader("FC Alsterbrüder U13")
    st.info("Diese Seite enthält Daten der Spieler und ist nur für das Team und die Eltern gedacht. Spieler melden sich links mit ihrer PIN an.")
    eltern_eingabe = st.text_input("Eltern-Passwort:", type="password", key="eltern_auth")
    if not (eltern_eingabe and hmac.compare_digest(eltern_eingabe.encode("utf-8"), eltern_passwort.encode("utf-8"))):
        if eltern_eingabe:
            st.error("Falsches Passwort.")
        st.stop()

# --- TERMINE: ANWESENHEIT AB TERMINBEGINN AUTOMATISCH ÜBERNEHMEN (Live-Beteiligung, bei jedem Öffnen der App) ---
if nur_spieler:
    fuehre_termin_antworten_zusammen(st.session_state.data)
    _auto_anzahl = automatische_anwesenheit(st.session_state.data, nur_spieler)
    if _auto_anzahl and speichere_daten(st.session_state.data) and is_trainer:
        st.toast(f"📥 Anwesenheit für {_auto_anzahl} vergangene(n) Termin(e) automatisch übernommen")

# --- FUT-KARTE (gemeinsam für Profil und Startseite) ---
def berechne_fut_karte(p, stats):
    """FUT-Karte und Radar-Werte eines Spielers (für Spieler-Profile und Spieler-Startseite)."""
    # --- GAUSS/GLÄTTUNG: SCHWELLENWERTE FÜR SAISONSTART & HIGHSCORES ---
    # 1. Ausbalanciertere Profil-Vorlagen (Nebenstats bleiben in den 40er/50er Rängen)
    POS_PROFILE = {
        "TW":   {"PAC": 0.85, "SHO": 0.80, "PAS": 0.70, "DRI": 0.88, "DEF": 0.45, "PHY": 0.82}, # Mapped to DIV, HAN, KIC, REF, SPD, POS
        "IV":   {"PAC": 0.62, "SHO": 0.48, "PAS": 0.60, "DRI": 0.55, "DEF": 0.88, "PHY": 0.85},
        "LIV":  {"PAC": 0.62, "SHO": 0.48, "PAS": 0.60, "DRI": 0.55, "DEF": 0.88, "PHY": 0.85},
        "RIV":  {"PAC": 0.62, "SHO": 0.48, "PAS": 0.60, "DRI": 0.55, "DEF": 0.88, "PHY": 0.85},
        "LV":   {"PAC": 0.80, "SHO": 0.50, "PAS": 0.68, "DRI": 0.68, "DEF": 0.78, "PHY": 0.78},
        "RV":   {"PAC": 0.80, "SHO": 0.50, "PAS": 0.68, "DRI": 0.68, "DEF": 0.78, "PHY": 0.78},
        "ZDM":  {"PAC": 0.65, "SHO": 0.52, "PAS": 0.75, "DRI": 0.68, "DEF": 0.82, "PHY": 0.80},
        "LZDM": {"PAC": 0.65, "SHO": 0.52, "PAS": 0.75, "DRI": 0.68, "DEF": 0.82, "PHY": 0.80},
        "RZDM": {"PAC": 0.65, "SHO": 0.52, "PAS": 0.75, "DRI": 0.68, "DEF": 0.82, "PHY": 0.80},
        "ZM":   {"PAC": 0.70, "SHO": 0.62, "PAS": 0.82, "DRI": 0.74, "DEF": 0.68, "PHY": 0.74},
        "LZM":  {"PAC": 0.70, "SHO": 0.62, "PAS": 0.82, "DRI": 0.74, "DEF": 0.68, "PHY": 0.74},
        "RZM":  {"PAC": 0.70, "SHO": 0.62, "PAS": 0.82, "DRI": 0.74, "DEF": 0.68, "PHY": 0.74},
        "ZOM":  {"PAC": 0.74, "SHO": 0.72, "PAS": 0.82, "DRI": 0.82, "DEF": 0.52, "PHY": 0.64},
        "LZOM": {"PAC": 0.74, "SHO": 0.72, "PAS": 0.82, "DRI": 0.82, "DEF": 0.52, "PHY": 0.64},
        "RZOM": {"PAC": 0.74, "SHO": 0.72, "PAS": 0.82, "DRI": 0.82, "DEF": 0.52, "PHY": 0.64},
        "LM":   {"PAC": 0.82, "SHO": 0.64, "PAS": 0.74, "DRI": 0.80, "DEF": 0.52, "PHY": 0.68},
        "RM":   {"PAC": 0.82, "SHO": 0.64, "PAS": 0.74, "DRI": 0.80, "DEF": 0.52, "PHY": 0.68},
        "LF":   {"PAC": 0.85, "SHO": 0.74, "PAS": 0.70, "DRI": 0.84, "DEF": 0.46, "PHY": 0.65},
        "RF":   {"PAC": 0.85, "SHO": 0.74, "PAS": 0.70, "DRI": 0.84, "DEF": 0.46, "PHY": 0.65},
        "MS":   {"PAC": 0.78, "SHO": 0.85, "PAS": 0.60, "DRI": 0.75, "DEF": 0.44, "PHY": 0.72},
        "LS":   {"PAC": 0.78, "SHO": 0.84, "PAS": 0.60, "DRI": 0.75, "DEF": 0.44, "PHY": 0.70},
        "RS":   {"PAC": 0.78, "SHO": 0.84, "PAS": 0.60, "DRI": 0.75, "DEF": 0.44, "PHY": 0.70}
    }

    DEFAULT_MUSTER = {"PAC": 0.68, "SHO": 0.60, "PAS": 0.68, "DRI": 0.68, "DEF": 0.58, "PHY": 0.68}
    PRIO_GEWICHTE = [0.50, 0.25, 0.15, 0.06, 0.04]

    pos_prios = p.get("positions", ["ZM"])
    if not pos_prios: pos_prios = ["ZM"]

    gewichte_summe = 0
    mixed_muster = {"PAC": 0.0, "SHO": 0.0, "PAS": 0.0, "DRI": 0.0, "DEF": 0.0, "PHY": 0.0}

    for idx, pos_code in enumerate(pos_prios[:5]):
        w = PRIO_GEWICHTE[idx]
        prof = POS_PROFILE.get(pos_code, DEFAULT_MUSTER)
        for attr in mixed_muster:
            mixed_muster[attr] += prof[attr] * w
        gewichte_summe += w

    if gewichte_summe > 0:
        for attr in mixed_muster:
            mixed_muster[attr] /= gewichte_summe

    # 2. Reale Leistungs-Punkte mit flacherer Zuwachskurve
    nur_echte_trainings = [t for t in ab_erstem_training(p.get("training", [])) if str(t.get("type", "")).strip().lower() == "training"]
    gesamt_tr = len(nur_echte_trainings)
    anw_tr = len([t for t in nur_echte_trainings if t.get("present")])
    tr_quote = (anw_tr / gesamt_tr * 100) if gesamt_tr > 0 else 60

    bonus_leistung = (
        (stats["⚽ Tore"] * 6) + 
        (stats["🅰️ Vorlagen"] * 5) + 
        (len(p.get("completed_challenges", [])) * 4) + 
        (len(p.get("solved_quizzes", [])) * 4) + 
        (p.get("winner_pics_count", 0) * 5) + 
        (stats["🏃‍♂️ Spiele"] * 2.5) + 
        ((tr_quote - 50) * 0.3)
    )

    # Start-OVR liegt bei 60 (solider Jugendspieler) und steigt nur durch echte Meilensteine in Richtung 90+
    ziel_durchschnitt = min(max(60 + int(bonus_leistung / 8), 45), 95)

    muster_schnitt = sum(mixed_muster.values()) / 6
    skalierung = ziel_durchschnitt / muster_schnitt if muster_schnitt > 0 else 1

    # 3. Finale Einzelwerte berechnen (Gedeckelt auf max 99, Einstieg in den 80er/90er Rängen erfordert Top-Leistung)
    pac = min(max(int(mixed_muster["PAC"] * skalierung), 1), 99)
    sho = min(max(int(mixed_muster["SHO"] * skalierung), 1), 99)
    pas = min(max(int(mixed_muster["PAS"] * skalierung), 1), 99)
    dri = min(max(int(mixed_muster["DRI"] * skalierung), 1), 99)
    df_val = min(max(int(mixed_muster["DEF"] * skalierung), 1), 99)
    phy = min(max(int(mixed_muster["PHY"] * skalierung), 1), 99)

    # Selbst verteilte Skillpunkte aus EP obendrauf (höchstens 99)
    _bonus = skill_bonus(p)
    pac, sho, pas = min(pac + _bonus["PAC"], 99), min(sho + _bonus["SHO"], 99), min(pas + _bonus["PAS"], 99)
    dri, df_val, phy = min(dri + _bonus["DRI"], 99), min(df_val + _bonus["DEF"], 99), min(phy + _bonus["PHY"], 99)

    # 4. Gesamt-Rating (OVR) berechnen
    ovr = int((pac + sho + pas + dri + df_val + phy) / 6)
    pos_main = p["positions"][0] if p["positions"] else "ZM"

    avg_pac = int(sum([sp.get("base_pac", 75) for sp in nur_spieler]) / len(nur_spieler))
    avg_sho = int(sum([sp.get("base_sho", 60) for sp in nur_spieler]) / len(nur_spieler))
    avg_pas = int(sum([sp.get("base_pas", 65) for sp in nur_spieler]) / len(nur_spieler))
    avg_dri = int(sum([sp.get("base_dri", 70) for sp in nur_spieler]) / len(nur_spieler))
    avg_def = int(sum([sp.get("base_def", 55) for sp in nur_spieler]) / len(nur_spieler))
    avg_phy = int(sum([sp.get("base_phy", 65) for sp in nur_spieler]) / len(nur_spieler))

    # Weichenstellung: Torwart oder Feldspieler
    if pos_main == "TW":
        lbl_1, val_1, avg_1 = "HEC", pac, avg_pac
        lbl_2, val_2, avg_2 = "FAN", sho, avg_sho
        lbl_3, val_3, avg_3 = "ABS", pas, avg_pas
        lbl_4, val_4, avg_4 = "REF", dri, avg_dri
        lbl_5, val_5, avg_5 = "TEM", df_val, avg_def
        lbl_6, val_6, avg_6 = "STE", phy, avg_phy
    else:
        lbl_1, val_1, avg_1 = "TEM", pac, avg_pac
        lbl_2, val_2, avg_2 = "SCH", sho, avg_sho
        lbl_3, val_3, avg_3 = "PAS", pas, avg_pas
        lbl_4, val_4, avg_4 = "DRI", dri, avg_dri
        lbl_5, val_5, avg_5 = "ABW", df_val, avg_def
        lbl_6, val_6, avg_6 = "KÖR", phy, avg_phy

    card_html = f"""
    <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&display=swap" rel="stylesheet">
    <div style="background: linear-gradient(135deg, #312783 0%, #1d1754 45%, #e0ad00 100%); 
                width: 260px; height: 350px; border-radius: 14px; padding: 20px; 
                color: white; font-family: 'Barlow Condensed', 'Arial Narrow', sans-serif; font-weight: 700; box-shadow: 0 10px 22px rgba(0,0,0,0.3);
                margin: 4px auto 30px; border: 3px solid #FDC300; position: relative; box-sizing: border-box;">
        <div style="font-size: 42px; font-weight: 900; line-height: 36px; float: left; text-align: center; width: 60px; color: #FDC300;">
            {ovr}<br><span style="font-size: 13px; font-weight: bold; color: white; background: #312783; padding: 1px 5px; border-radius: 3px;">{pos_main}</span>
        </div>
        <img src="{FCA_LOGO_SRC}" alt="" style="width: 52px; height: 52px; position: absolute; right: 18px; top: 16px; opacity: 0.9;">
        <div style="clear: both; height: 10px;"></div>
        <div style="text-align: center; font-size: 26px; margin-bottom: 12px; border-bottom: 2px solid #FDC300; padding-bottom: 4px; text-transform: uppercase; letter-spacing: 1px;">
            {esc(p['name'])}
        </div>
        <div style="display: flex; justify-content: space-between; font-size: 17px; line-height: 26px;">
            <div style="width: 45%; text-align: left;">
                <div><span style="color:#FDC300;">{val_1}</span> {lbl_1}</div>
                <div><span style="color:#FDC300;">{val_2}</span> {lbl_2}</div>
                <div><span style="color:#FDC300;">{val_3}</span> {lbl_3}</div>
            </div>
            <div style="width: 45%; text-align: left; border-left: 1px solid rgba(255,255,255,0.2); padding-left: 15px; box-sizing: border-box;">
                <div><span style="color:#FDC300;">{val_4}</span> {lbl_4}</div>
                <div><span style="color:#FDC300;">{val_5}</span> {lbl_5}</div>
                <div><span style="color:#FDC300;">{val_6}</span> {lbl_6}</div>
            </div>
        </div>
        <div style="position: absolute; bottom: 10px; left: 0; width: 100%; text-align: center; font-size: 11px; font-family: sans-serif; color: rgba(255,255,255,0.7); letter-spacing: 0.5px;">
            FC Alsterbrüder U13 • Nr. {esc(p.get('number', '-'))}
        </div>
    </div>
    """
    return {"card_html": card_html, "labels": [lbl_1, lbl_2, lbl_3, lbl_4, lbl_5, lbl_6],
            "werte": [val_1, val_2, val_3, val_4, val_5, val_6], "schnitt": [avg_1, avg_2, avg_3, avg_4, avg_5, avg_6]}

def zeige_fut_radar(p, fut):
    """Radar: Skill-Profil gegen Team-Durchschnitt."""
    categories = fut["labels"]
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(r=fut["werte"] + fut["werte"][:1], theta=categories + [categories[0]],
                                        fill="toself", name=p["name"], line_color="#FDC300"))
    fig_radar.add_trace(go.Scatterpolar(r=fut["schnitt"] + fut["schnitt"][:1], theta=categories + [categories[0]],
                                        fill="toself", name="Team-Schnitt", line_color="#6c63d9", opacity=0.45))
    fig_radar.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(visible=True, range=[0, 100])),
                            showlegend=True, height=270, margin=dict(l=40, r=40, t=20, b=20), plot_bgcolor="rgba(0,0,0,0)",
                            paper_bgcolor="rgba(0,0,0,0)")
    zeige_diagramm(fig_radar)

# --- SPIELER-STARTSEITE: NÄCHSTE TERMINE, ABSAGE-COUNTDOWN UND ANTWORT-KNÖPFE ---
COUNTDOWN_AB_STUNDEN = 24  # Live-Countdown erscheint ab 24 Stunden vor der Absagefrist

def kommende_termine_fuer_spieler(spieler_id, anzahl=4):
    """Die nächsten Termine, für die der Spieler eingeplant ist (noch nicht begonnen)."""
    jetzt = jetzt_hamburg()
    liste = []
    for t in st.session_state.data.get("termine", []):
        beginn = termin_beginn(t)
        if beginn and beginn > jetzt and spieler_status(t, spieler_id) != "nicht_nominiert":
            liste.append(t)
    liste.sort(key=lambda t: termin_beginn(t))
    return liste[:anzahl]

def dauer_text(sekunden):
    """z. B. '2 Tage 5 Std.' oder '3 Std. 20 Min.'"""
    sekunden = max(int(sekunden), 0)
    tage, rest = divmod(sekunden, 86400)
    stunden, rest = divmod(rest, 3600)
    minuten = rest // 60
    if tage:
        return f"{tage} {'Tag' if tage == 1 else 'Tage'} {stunden} Std."
    if stunden:
        return f"{stunden} Std. {minuten} Min."
    return f"{minuten} Min."

def zeige_absage_countdown(termin):
    """Zeigt, wie lange noch zu- oder abgesagt werden kann. Ab 24 Stunden vor der Frist als laufende Uhr."""
    if termin.get("ausgefallen"):
        return
    frist = termin_frist(termin)
    if not frist:
        return
    rest_sekunden = int((frist - jetzt_hamburg()).total_seconds())
    if rest_sekunden <= 0:
        st.caption(f"🔒 Die Frist für Zu- und Absagen ist abgelaufen ({frist_text(termin)}). Änderungen bitte direkt beim Trainer melden.")
        return
    if rest_sekunden > COUNTDOWN_AB_STUNDEN * 3600:
        st.markdown(f"⏰ Zu-/Absage möglich bis **{esc(frist_text(termin))}** · noch {dauer_text(rest_sekunden)}")
        return
    # Laufender Countdown: Die Restzeit wird auf dem Server berechnet und im Browser heruntergezählt
    # (so stimmt die Anzeige auch, wenn das Handy eine andere Zeitzone eingestellt hat)
    dringend = rest_sekunden <= 3 * 3600
    farbe = "#b91c1c" if dringend else "#b45309"
    hintergrund = "#fef2f2" if dringend else "#fffbeb"
    rand = "#fecaca" if dringend else "#fde68a"
    zeige_html(f"""
<style>html, body {{ margin:0; padding:0; overflow:hidden; }}</style>
<div style="font-family: sans-serif; background:{hintergrund}; border:1px solid {rand}; border-radius:14px;
            padding:12px 16px; display:flex; align-items:center; gap:14px; flex-wrap:wrap;">
  <div style="font-size:28px;">⏳</div>
  <div style="flex:1; min-width:180px;">
    <div style="font-size:13px; color:#475569;">Noch Zeit zum Zu- oder Absagen (bis {esc(frist_text(termin))})</div>
    <div id="fca_uhr" style="font-size:30px; font-weight:800; color:{farbe}; letter-spacing:1px; font-variant-numeric: tabular-nums;">--:--:--</div>
  </div>
</div>
<script>
  let rest = {rest_sekunden};
  const uhr = document.getElementById("fca_uhr");
  function zeichne() {{
    if (rest <= 0) {{ uhr.textContent = "Frist abgelaufen"; return; }}
    const h = Math.floor(rest / 3600), m = Math.floor((rest % 3600) / 60), s = rest % 60;
    uhr.textContent = String(h).padStart(2, "0") + ":" + String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0");
    rest -= 1;
  }}
  zeichne();
  setInterval(zeichne, 1000);
</script>
""", height=112)

def zeige_termin_details(t):
    details = []
    if t.get("treffen"): details.append(f"Treffen {t['treffen']} Uhr")
    if t.get("beginn") and t.get("ende"): details.append(f"{t['beginn']}–{t['ende']} Uhr")
    if t.get("ort"): details.append(f"📍 {t['ort']}")
    if details: st.caption(" · ".join(details))
    if t.get("notiz"): st.caption(f"📝 {t['notiz']}")

def zeige_antwort_bereich(t, spieler_id, prefix):
    """Status des Spielers und Knöpfe Dabei / Vielleicht / Absagen (für Termine-Reiter und Startseite)."""
    sid = str(spieler_id)
    status = spieler_status(t, sid)
    kommentar_alt = spieler_kommentar(t, sid)
    status_saetze = {"zu": "✅ Du bist dabei", "vielleicht": "🤔 Du hast „vielleicht“ angegeben", "ab": "❌ Du hast abgesagt"}
    if status == "nicht_nominiert":
        st.write("➖ Für diesen Termin bist du nicht eingeplant.")
    elif status == "unentschuldigt":
        st.write("🚫 Für diesen Termin bist du als unentschuldigt eingetragen.")
    else:
        st.write(status_saetze[status] + (f" · 💬 „{kommentar_alt}“" if kommentar_alt else "") + ".")
        if frist_abgelaufen(t):
            st.caption(f"Die Frist für Zu- und Absagen ist abgelaufen ({frist_text(t)}). Änderungen bitte direkt beim Trainer melden.")
        else:
            kommentar = st.text_input("Grund (Pflicht bei Vielleicht und Absage) · Kommentar (optional bei Zusage)", value=kommentar_alt, key=f"{prefix}_grund_{t['id']}",
                                      placeholder="z. B. krank, Familienfeier oder: komme 10 Min. später")
            b_zu, b_viel, b_ab = st.columns(3)
            neue_wahl = None
            if b_zu.button("✅ Dabei", key=f"{prefix}_zu_{t['id']}", use_container_width=True, type="primary" if status == "zu" else "secondary"):
                neue_wahl = "zu"
            if b_viel.button("🤔 Vielleicht", key=f"{prefix}_vl_{t['id']}", use_container_width=True, type="primary" if status == "vielleicht" else "secondary"):
                neue_wahl = "vielleicht"
            if b_ab.button("❌ Absagen", key=f"{prefix}_ab_{t['id']}", use_container_width=True, type="primary" if status == "ab" else "secondary"):
                neue_wahl = "ab"
            if neue_wahl in ("vielleicht", "ab") and not kommentar.strip():
                st.error("Bitte gib bei „Vielleicht“ und „Absagen“ den Grund an.")
            elif neue_wahl:
                fuehre_termin_antworten_zusammen(st.session_state.data)
                setze_antwort(t, sid, neue_wahl, kommentar)
                if speichere_daten(st.session_state.data):
                    st.toast({"zu": "✅ Zusage gespeichert", "vielleicht": "🤔 „Vielleicht“ gespeichert", "ab": "❌ Absage gespeichert"}[neue_wahl])
                st.rerun()
            st.caption("Der markierte Knopf ist deine aktuelle Antwort. Einen geänderten Grund oder Kommentar speicherst du mit einem Klick auf deine Antwort.")

def teilnahme_nach_art(spieler):
    """Trainings und Spiele getrennt: (Trainings dabei, Trainings gesamt, Spiele dabei, Spiele gesamt), ab dem ersten Training."""
    spiel_woerter = ("spiel", "match", "game", "turnier", "liga", "pokal")
    tr_da = tr_ges = sp_da = sp_ges = 0
    for t in ab_erstem_training(spieler.get("training", [])):
        typ = str(t.get("type", "Training")).strip().lower()
        if typ == "training":
            tr_ges += 1
            tr_da += 1 if t.get("present") else 0
        elif "training" not in typ and any(w in typ for w in spiel_woerter):
            sp_ges += 1
            sp_da += 1 if t.get("present") else 0
    return tr_da, tr_ges, sp_da, sp_ges

CLUB_STUFEN = [(50, "🥉 Bronze-Club"), (75, "🥈 Silber-Club"), (90, "🥇 Gold-Club")]

def ist_training(termin):
    """True für Trainingseinheiten (Typ enthält „Training“), False für Spiele, Turniere und Events."""
    return "training" in str(termin.get("type", "Training")).strip().lower()

def vergangene_termine_sortiert(spieler, nur_training=False):
    """Vergangene, gezählte Termine des Spielers (ab erstem Training), ältester zuerst.
    nur_training=True: nur Trainingseinheiten (für die Anwesenheits-EP)."""
    heute_str = jetzt_hamburg().strftime("%Y-%m-%d")
    liste = [t for t in ab_erstem_training(spieler.get("training", []))
             if zaehlt_standardmaessig(t.get("type", "Training"))
             and (not nur_training or ist_training(t))
             and normalisiere_datum(t.get("date")) and normalisiere_datum(t.get("date")) <= heute_str]
    return sorted(liste, key=lambda t: normalisiere_datum(t.get("date")))

def anwesenheit_ep_fuer_quote(quote):
    """EP für einen besuchten Termin, gestaffelt nach dem Club zu diesem Zeitpunkt."""
    if quote >= 90: return 5   # Gold-Club
    if quote >= 75: return 4   # Silber-Club
    if quote >= 50: return 3   # Bronze-Club
    return 2

def anwesenheits_ep(spieler):
    """EP aus der Anwesenheit, berechnet aus den vorhandenen Terminen (wird nicht gespeichert).
    Jeder besuchte Termin zählt mit der Quote, die der Spieler an diesem Tag hatte.
    Rutscht er später in einen niedrigeren Club, bleiben die schon verdienten EP erhalten."""
    ep = da = gesamt = 0
    for t in vergangene_termine_sortiert(spieler, nur_training=True):
        gesamt += 1
        if t.get("present"):
            da += 1
            ep += anwesenheit_ep_fuer_quote(da / gesamt * 100)
    return ep

def ep_aufschluesselung(spieler):
    """Zeilen für die EP-Berechnung eines Spielers (nur Trainer-Ansicht).
    Challenges und Quiz werden mit ihren aktuellen Punkten aus dem Katalog bewertet. Was sich im gespeicherten
    EP-Feld keiner Quelle eindeutig zuordnen lässt (gelöschte Aufgaben, geänderte Punkte, Handeinträge), steht unter „Sonstige/Rest“."""
    zeilen = []
    # Anwesenheit nach Club zum jeweiligen Zeitpunkt
    stufen = {5: "🥇 Gold-Club (90 %+)", 4: "🥈 Silber-Club (75 %+)", 3: "🥉 Bronze-Club (50 %+)", 2: "unter 50 %"}
    anzahl = {5: 0, 4: 0, 3: 0, 2: 0}
    da = gesamt = 0
    for t in vergangene_termine_sortiert(spieler, nur_training=True):
        gesamt += 1
        if t.get("present"):
            da += 1
            anzahl[anwesenheit_ep_fuer_quote(da / gesamt * 100)] += 1
    for ep_wert in (5, 4, 3, 2):
        if anzahl[ep_wert]:
            zeilen.append({"Quelle": f"Training {stufen[ep_wert]}", "Berechnung": f"{anzahl[ep_wert]} Trainings × {ep_wert} EP",
                           "EP": anzahl[ep_wert] * ep_wert})
    # Gespeicherte EP aufteilen
    gespeichert = int(spieler.get("points", 0) or 0)
    ch_punkte = {f"ch_id_{c.get('id')}": int(c.get("points", 25) or 0) for c in st.session_state.data.get("challenge_pool", [])}
    ch_erledigt = spieler.get("completed_challenges", [])
    ch_bekannt = [c for c in ch_erledigt if c in ch_punkte]
    ch_ep = sum(ch_punkte[c] for c in ch_bekannt)
    if ch_erledigt:
        zeilen.append({"Quelle": "⚡ Challenges", "Berechnung": f"{len(ch_bekannt)} geschafft" + (f" (+{len(ch_erledigt) - len(ch_bekannt)} nicht mehr im Katalog)" if len(ch_bekannt) < len(ch_erledigt) else ""),
                       "EP": ch_ep})
    q_punkte = {q.get("id"): int(q.get("points", 10) or 0) for q in st.session_state.data.get("quiz_pool", [])}
    q_geloest = spieler.get("solved_quizzes", [])
    q_bekannt = [q for q in q_geloest if q in q_punkte]
    q_ep = sum(q_punkte[q] for q in q_bekannt)
    if q_geloest:
        zeilen.append({"Quelle": "🧩 Taktik-Quiz", "Berechnung": f"{len(q_bekannt)} {'Frage' if len(q_bekannt) == 1 else 'Fragen'} gelöst" + (f" (+{len(q_geloest) - len(q_bekannt)} nicht mehr im Katalog)" if len(q_bekannt) < len(q_geloest) else ""),
                       "EP": q_ep})
    fotos = int(spieler.get("winner_pics_count", 0) or 0)
    if fotos:
        zeilen.append({"Quelle": "📸 Siegerfotos", "Berechnung": f"{fotos} × {SIEGERFOTO_EP} EP", "EP": fotos * SIEGERFOTO_EP})
    rest = gespeichert - ch_ep - q_ep - fotos * SIEGERFOTO_EP
    if rest:
        zeilen.append({"Quelle": "❔ Sonstige/Rest", "Berechnung": "nicht eindeutig zuzuordnen (z. B. gelöschte Aufgaben, später geänderte Punkte)", "EP": rest})
    for b in bonus_ep_eintraege(spieler):
        zeilen.append({"Quelle": f"🎁 Bonus vom Trainer ({normalisiere_datum(b.get('datum')) or b.get('datum', '')})",
                       "Berechnung": str(b.get("grund", "")), "EP": int(b.get("ep", 0) or 0)})
    _bonus_text = f" + {bonus_ep_summe(spieler)} Bonus vom Trainer" if bonus_ep_summe(spieler) else ""
    zeilen.append({"Quelle": "Σ Gesamt", "Berechnung": f"{gespeichert} gespeichert + {anwesenheits_ep(spieler)} aus Trainings{_bonus_text}", "EP": gesamt_ep(spieler)})
    return zeilen

# Bonus-EP vom Trainer mit Grund (von Pascal am 30.12.2026 freigegeben).
# Pro Spieler eine Liste "bonus_ep" mit Einträgen {"datum": "JJJJ-MM-TT", "ep": Zahl, "grund": Text}.
def bonus_ep_eintraege(spieler):
    return [b for b in (spieler.get("bonus_ep") or []) if isinstance(b, dict)]

def bonus_ep_summe(spieler):
    return sum(int(b.get("ep", 0) or 0) for b in bonus_ep_eintraege(spieler))

def gesamt_ep(spieler):
    """Gespeicherte EP (Challenges, Quiz, Siegerfotos), EP aus der Anwesenheit und Bonus-EP vom Trainer."""
    return int(spieler.get("points", 0) or 0) + anwesenheits_ep(spieler) + bonus_ep_summe(spieler)

# EP-Verteilung durch die Spieler (von Pascal am 30.12.2026 freigegeben).
# Pro Spieler zwei Felder: "skill_bonus" (Punkte je Skill) und "ep_verteilt" (schon eingelöste EP).
# Eine bestätigte Verteilung ist endgültig. Das Level hängt weiter an allen verdienten EP.
EP_PRO_SKILLPUNKT = 10
SIEGERFOTO_EP = 5             # EP je Siegerfoto (von Pascal am 30.12.2026 von 15 auf 5 gesenkt)
CHALLENGE_EP_STANDARD = 15    # Vorschlag für neue Challenges (vorher 25); bestehende Challenges behalten ihre Punkte
SKILL_SCHLUESSEL = ["PAC", "SHO", "PAS", "DRI", "DEF", "PHY"]
# Deutsche Abkürzungen nur für die Anzeige (die Schlüssel in den Daten bleiben englisch)
SKILL_ANZEIGE = {"PAC": "TEM", "SHO": "SCH", "PAS": "PAS", "DRI": "DRI", "DEF": "ABW", "PHY": "KÖR"}

def skill_bonus(spieler):
    """Von Spieler selbst verteilte Bonuspunkte je Skill (fehlt das Feld, überall 0)."""
    bonus = spieler.get("skill_bonus") or {}
    return {k: int(bonus.get(k, 0) or 0) for k in SKILL_SCHLUESSEL}

def freie_skillpunkte(spieler):
    """Wie viele Skillpunkte der Spieler noch verteilen kann."""
    frei_ep = gesamt_ep(spieler) - int(spieler.get("ep_verteilt", 0) or 0)
    return max(frei_ep // EP_PRO_SKILLPUNKT, 0)

def anwesenheits_serie(termine_sortiert):
    """(aktuelle Serie, längste Serie): Termine in Folge dabei."""
    aktuell = laengste = lauf = 0
    for t in termine_sortiert:
        lauf = lauf + 1 if t.get("present") else 0
        laengste = max(laengste, lauf)
    for t in reversed(termine_sortiert):
        if not t.get("present"):
            break
        aktuell += 1
    return aktuell, laengste

def naechste_stufe(wert, stufen):
    """Nächste Stufe über dem Wert als (Schwelle, Name, Startwert der aktuellen Stufe) oder None."""
    start = 0
    for schwelle, name in stufen:
        if wert < schwelle:
            return schwelle, name, start
        start = schwelle
    return None

STATUS_SYMBOL = {"zu": "✅", "vielleicht": "🤔", "ab": "❌", "unentschuldigt": "🚫", "nicht_nominiert": "➖"}

# --- UI: NAVIGATION REORGANISIEREN ---
# Spieler-Profile (FUT-Karten aller Spieler) nur für den Trainer. Spieler sehen ihre eigene Karte auf „🏠 Mein Bereich“.
available_tabs = ["📊 Übersicht", "📅 Termine", "📜 Team-DNA", "📐 Standards"] + (["🔍 Spieler-Profile"] if is_trainer else []) + ["📖 Spielübersicht", "🎮 Challenge & Quiz"]

if logged_in_player and not is_trainer: available_tabs.insert(0, "🏠 Mein Bereich")
if logged_in_player or is_trainer: available_tabs += ["🎥 Videoanalyse"]
if is_trainer: available_tabs += ["🏃‍♂️ Kader", "⚽ Spiel loggen", "🤖 KI Twin-Teams", "📥 Import (SpielerPlus)", "📋 Trainingsplaner"]
available_tabs += ["🏆 Liga-Zentrale"]

tab_slugs = {
    "🏠 Mein Bereich": "start", "📊 Übersicht": "uebersicht", "📅 Termine": "termine", "📜 Team-DNA": "dna", "📐 Standards": "standards", "🔍 Spieler-Profile": "profile", 
    "📖 Spielübersicht": "spieluebersicht", "🎮 Challenge & Quiz": "challenge", "🎥 Videoanalyse": "video", 
    "🏃‍♂️ Kader": "kader", "⚽ Spiel loggen": "spiel-loggen", "🤖 KI Twin-Teams": "ki-teams", 
    "📥 Import (SpielerPlus)": "import", "📋 Trainingsplaner": "planer", "🏆 Liga-Zentrale": "liga"
}
slug_to_tab = {v: k for k, v in tab_slugs.items()}
url_slug = st.query_params.get("tab", "uebersicht")
default_tab = slug_to_tab.get(url_slug, "📊 Übersicht")
# Bei jedem Einloggen eines Spielers (PIN oder „Angemeldet bleiben“) immer zuerst seine Startseite zeigen.
# Danach kann er frei zwischen den Reitern wechseln. Nach dem Abmelden wird der Merker gelöscht.
if logged_in_player and not is_trainer:
    if st.session_state.get("startseite_gezeigt_fuer") != str(logged_in_player["id"]):
        st.session_state["startseite_gezeigt_fuer"] = str(logged_in_player["id"])
        default_tab = "🏠 Mein Bereich"
        st.session_state["nav_neu_aufbauen"] = st.session_state.get("nav_neu_aufbauen", 0) + 1
else:
    st.session_state.pop("startseite_gezeigt_fuer", None)

if default_tab not in available_tabs: default_index = 0
else: default_index = available_tabs.index(default_tab)

# --- KOPFZEILE ---
modus_text = "Trainer-Modus" if is_trainer else ("Spieler-Login" if logged_in_player else "Eltern-Modus")
st.markdown(f"""
<div class="fca-header">
    <img class="fca-logo" src="{FCA_LOGO_SRC}" alt="Vereinslogo FC Alsterbrüder">
    <div>
        <div class="fca-title">Alsterbrüder <span>U13</span></div>
        <div class="fca-sub">FC Alsterbrüder · Team-Zentrale</div>
    </div>
    <div class="fca-mode">{modus_text}</div>
</div>
""", unsafe_allow_html=True)

# --- NAVIGATION: 5 Bereiche (unten bzw. oben am Computer) + Unterreiter ---
# Die Reiter-Namen (mit Emoji) bleiben intern gleich, damit alle Seiten unverändert funktionieren.
# Angezeigt werden sie ohne Emoji.
# Die Reihenfolge hier ist auch die Reihenfolge der Unterreiter.
# Jeder sieht nur die Seiten, die er nutzen darf (Spieler: Start, Team, Termine, Spiele, Training;
# Trainer: Team, Termine, Spiele, Training, Kader; Eltern: Team, Termine, Spiele, Training).
TAB_BEREICH = {
    "🏠 Mein Bereich": "Start",
    "📊 Übersicht": "Team", "🔍 Spieler-Profile": "Team", "📜 Team-DNA": "Team", "📐 Standards": "Team",
    "📅 Termine": "Termine",
    "📖 Spielübersicht": "Spiele", "⚽ Spiel loggen": "Spiele", "🤖 KI Twin-Teams": "Spiele", "🏆 Liga-Zentrale": "Spiele",
    "📋 Trainingsplaner": "Training", "🎮 Challenge & Quiz": "Training", "🎥 Videoanalyse": "Training",
    "🏃‍♂️ Kader": "Kader", "📥 Import (SpielerPlus)": "Kader",
}
BEREICH_ICON = {"Start": ":material/home:", "Team": ":material/groups:", "Termine": ":material/calendar_month:",
                "Spiele": ":material/emoji_events:", "Training": ":material/sports:", "Kader": ":material/badge:"}

def tab_anzeigename(tab):
    """Reiter-Name ohne Emoji, z. B. '📊 Übersicht' -> 'Übersicht'."""
    return tab.split(" ", 1)[1] if " " in tab else tab

verfuegbare_bereiche = [b for b in BEREICH_ICON if any(TAB_BEREICH.get(t) == b for t in available_tabs)]
start_tab = available_tabs[default_index]
start_bereich = TAB_BEREICH.get(start_tab, verfuegbare_bereiche[0])
nav_suffix = f"{st.session_state.get('nav_neu_aufbauen', 0)}_{len(available_tabs)}"

with st.container(key="fca_bereich"):
    gewaehlter_bereich = st.radio("Bereich", options=verfuegbare_bereiche, index=verfuegbare_bereiche.index(start_bereich),
                                  horizontal=True, label_visibility="collapsed",
                                  format_func=lambda b: f"{BEREICH_ICON[b]} {b}", key=f"fca_bereich_{nav_suffix}")

bereich_tabs = [t for t in TAB_BEREICH if TAB_BEREICH[t] == gewaehlter_bereich and t in available_tabs]
if len(bereich_tabs) > 1:
    with st.container(key="fca_unternav"):
        selected_tab = st.radio("Seite", options=bereich_tabs,
                                index=bereich_tabs.index(start_tab) if start_tab in bereich_tabs else 0,
                                horizontal=True, label_visibility="collapsed", format_func=tab_anzeigename,
                                key=f"fca_seite_{gewaehlter_bereich}_{nav_suffix}")
else:
    selected_tab = bereich_tabs[0]
neuer_slug = tab_slugs[selected_tab]

if st.query_params.get("tab") != neuer_slug:
    st.query_params["tab"] = neuer_slug
    st.rerun()

st.write("")

# --- TAB 0: MEIN BEREICH (Startseite für angemeldete Spieler) ---
if selected_tab == "🏠 Mein Bereich" and logged_in_player:
    ich = logged_in_player
    sid = str(ich["id"])
    fuehre_termin_antworten_zusammen(st.session_state.data)
    meine_stats = berechne_statistiken(ich)
    vorname = str(ich.get("name", "")).split(" ")[0] or "Alsterbruder"
    punkte = gesamt_ep(ich)
    stunde = jetzt_hamburg().hour
    gruss = "Guten Morgen" if stunde < 11 else ("Hallo" if stunde < 18 else "Guten Abend")
    nr_text = f"#{meine_stats['Nr.']}" if meine_stats["Nr."] is not None else "⚽"

    _chips = [f"{berechne_level(punkte)} · {punkte} EP"]
    if meine_stats["Meilenstein"] != "-":
        _chips.append(meine_stats["Meilenstein"])
    _chips += meine_stats["Badges"]
    chips_html = "".join(f'<span class="fca-chip">{esc(c)}</span>' for c in _chips)
    held_html = (
        '<div class="fca-hero">'
        f'<div class="fca-hero-nr">{esc(nr_text)}</div>'
        '<div class="fca-hero-text">'
        f'<div class="fca-hero-gruss">{gruss}, {esc(vorname)}! 👋</div>'
        f'<div class="fca-hero-info">{esc(meine_stats["Positionen"])} · FC Alsterbrüder U13</div>'
        f'<div class="fca-hero-chips">{chips_html}</div>'
        '</div></div>'
    )

    st.markdown(f"""
<style>
  .fca-hero {{ display:flex; align-items:center; gap:18px; padding:20px 22px; border-radius:18px; margin-bottom:14px;
              background: radial-gradient(circle at 85% 20%, rgba(253,195,0,0.35) 0, rgba(253,195,0,0) 45%),
                          linear-gradient(135deg, #1d1754 0%, #312783 70%); color:#fff; }}
  .fca-hero-nr {{ width:72px; height:72px; border-radius:18px; background:#FDC300; color:#1d1754; flex-shrink:0;
                 display:flex; align-items:center; justify-content:center; font-size:28px; font-weight:900; }}
  .fca-hero-gruss {{ font-family:'Barlow Condensed', sans-serif; font-size:1.7rem; font-weight:800; line-height:1.1; letter-spacing:0.5px; }}
  .fca-hero-info {{ opacity:0.85; font-size:0.92rem; margin-top:2px; }}
  .fca-hero-text {{ display:flex; flex-direction:column; justify-content:center; min-width:0; }}
  .fca-hero-gruss, .fca-hero-info {{ margin:0; }}
  .fca-hero-chips {{ display:flex; gap:6px; flex-wrap:wrap; align-items:center; margin-top:10px; }}
  .fca-chip {{ display:inline-flex; align-items:center; height:26px; line-height:1; white-space:nowrap;
              background:rgba(255,255,255,0.14); border:1px solid rgba(255,255,255,0.25); border-radius:999px;
              padding:0 12px; font-size:0.8rem; font-weight:600; color:#fff; }}
  @media (max-width: 640px) {{ .fca-hero {{ padding:16px; }} .fca-hero-nr {{ width:56px; height:56px; font-size:22px; }}
                              .fca-hero-gruss {{ font-size:1.2rem; }} }}
</style>
{held_html}
""", unsafe_allow_html=True)

    meine_termine = kommende_termine_fuer_spieler(sid, anzahl=4)

    # Nächster Termin mit Countdown und Antwort-Knöpfen
    st.markdown("#### Dein nächster Termin")
    if not meine_termine:
        st.info("Gerade ist kein Termin für dich eingetragen. Schau später wieder rein.")
    else:
        naechster = meine_termine[0]
        with st.container(border=True):
            if naechster.get("ausgefallen"):
                st.markdown(f"~~{termin_kurztext(naechster)}~~ · **❌ Fällt aus**")
            else:
                beginn = termin_beginn(naechster)
                bis_beginn = (beginn - jetzt_hamburg()).total_seconds() if beginn else 0
                st.markdown(f"**{termin_kurztext(naechster)}**")
                st.caption(f"Beginnt in {dauer_text(bis_beginn)}")
            zeige_termin_details(naechster)
            if not naechster.get("ausgefallen"):
                zeige_absage_countdown(naechster)
                zeige_antwort_bereich(naechster, sid, "start")

    # Persönliche Zahlen
    st.markdown("#### Deine Saison")
    tr_da, tr_ges, sp_da, sp_ges = teilnahme_nach_art(ich)
    k2, k3 = st.columns(2)
    k2.metric("🏃‍♂️ Trainingsbeteiligung", f"{round(tr_da / tr_ges * 100) if tr_ges else 0} %",
              help=f"{tr_da} von {tr_ges} Trainings seit deinem ersten Training")
    k3.metric("⚽ Spiele", f"{sp_da} von {sp_ges}",
              help=f"{round(sp_da / sp_ges * 100) if sp_ges else 0} % der Spiele seit deinem ersten Training")

    # Eigene FUT-Karte mit Skill-Radar (nur die eigene, die anderen Karten sieht nur der Trainer)
    st.markdown("#### Deine FUT-Karte")
    meine_fut = berechne_fut_karte(ich, meine_stats)
    f_karte, f_radar = st.columns([1, 2])
    with f_karte:
        zeige_html(meine_fut["card_html"], height=380, auto_hoehe=True)
    with f_radar:
        zeige_fut_radar(ich, meine_fut)

    # EP auf die eigenen Skills verteilen (einmal bestätigt, nicht mehr änderbar)
    frei = freie_skillpunkte(ich)
    mein_bonus = skill_bonus(ich)
    with st.expander(f"⭐ EP auf deine Skills verteilen ({frei} {'Punkt' if frei == 1 else 'Punkte'} frei)", expanded=frei > 0):
        st.caption(f"Je {EP_PRO_SKILLPUNKT} EP bekommst du 1 Skillpunkt. Dein Level bleibt dabei gleich. "
                   "Achtung: Eine bestätigte Verteilung ist endgültig und lässt sich nicht mehr ändern.")
        if any(mein_bonus.values()):
            st.markdown("**Schon verteilt:** " + ", ".join(
                f"{lbl} +{mein_bonus[k]}" for k, lbl in zip(SKILL_SCHLUESSEL, meine_fut["labels"]) if mein_bonus[k]))
        if frei <= 0:
            noch_ep = EP_PRO_SKILLPUNKT - (gesamt_ep(ich) - int(ich.get("ep_verteilt", 0) or 0))
            st.info(f"Gerade keine freien Punkte. Noch {max(noch_ep, 1)} EP bis zum nächsten Skillpunkt.")
        else:
            with st.form(f"ep_verteilen_{sid}"):
                ep_spalten = st.columns(3)
                auswahl = {}
                for i, (k, lbl, wert) in enumerate(zip(SKILL_SCHLUESSEL, meine_fut["labels"], meine_fut["werte"])):
                    auswahl[k] = ep_spalten[i % 3].number_input(f"{lbl} (jetzt {wert})", min_value=0,
                                                                max_value=max(min(frei, 99 - int(wert)), 0), value=0, step=1,
                                                                key=f"ep_{k}_{sid}")
                endgueltig = st.checkbox("Mir ist klar: Diese Verteilung kann ich nicht mehr ändern.", key=f"ep_ok_{sid}")
                if st.form_submit_button("✅ Verteilung endgültig bestätigen", type="primary"):
                    summe = sum(int(v) for v in auswahl.values())
                    if summe == 0:
                        st.error("Du hast noch keine Punkte verteilt.")
                    elif summe > freie_skillpunkte(ich):
                        st.error(f"Du hast {summe} Punkte gewählt, frei sind aber nur {freie_skillpunkte(ich)}.")
                    elif not endgueltig:
                        st.error("Bitte bestätige zuerst das Häkchen.")
                    else:
                        neuer_bonus = skill_bonus(ich)
                        for k, v in auswahl.items():
                            neuer_bonus[k] += int(v)
                        ich["skill_bonus"] = neuer_bonus
                        ich["ep_verteilt"] = int(ich.get("ep_verteilt", 0) or 0) + summe * EP_PRO_SKILLPUNKT
                        if speichere_daten(st.session_state.data):
                            st.toast(f"⭐ {summe} Skillpunkte verteilt!", icon="✅")
                        for k in SKILL_SCHLUESSEL:
                            st.session_state.pop(f"ep_{k}_{sid}", None)
                        st.session_state.pop(f"ep_ok_{sid}", None)
                        st.rerun()

    # Serie, Siegerfotos und Formkurve
    vergangene = vergangene_termine_sortiert(ich)
    serie_aktuell, serie_laengste = anwesenheits_serie(vergangene)
    siegerfotos = ich.get("winner_pics_count", 0) or 0
    s1, s2 = st.columns(2)
    s1.metric("🔥 Serie", f"{serie_aktuell} in Folge", help="Termine, bei denen du zuletzt ohne Unterbrechung dabei warst.")
    s2.metric("📸 Siegerfotos", f"{siegerfotos}x")
    st.caption(f"🏅 Deine längste Serie bisher: {serie_laengste} Termine in Folge")

    if vergangene:
        letzte = vergangene[-10:]
        punkte_html = "".join(
            f'<span title="{esc(normalisiere_datum(t.get("date")))} · {esc(t.get("type", "Training"))}" '
            f'style="display:inline-flex; align-items:center; justify-content:center; width:30px; height:30px; border-radius:50%; '
            f'font-size:15px; background:{"#dcfce7" if t.get("present") else "#fee2e2"}; '
            f'border:1px solid {"#86efac" if t.get("present") else "#fca5a5"};">{"✅" if t.get("present") else "❌"}</span>'
            for t in letzte)
        st.markdown("**📈 Deine Form (letzte Termine, rechts der neueste)**")
        st.markdown(f'<div style="display:flex; gap:6px; flex-wrap:wrap; margin-bottom:8px;">{punkte_html}</div>', unsafe_allow_html=True)

    # Fortschritt zum nächsten Level und zum nächsten Meilenstein-Club
    st.markdown("#### Dein Weg nach oben")
    level_ziel = naechste_stufe(punkte, LEVEL_STUFEN)
    if level_ziel:
        schwelle, name, start = level_ziel
        st.progress(min(max((punkte - start) / (schwelle - start), 0.0), 1.0),
                    text=f"Level: noch {schwelle - punkte} EP bis {name} ({punkte} von {schwelle} EP)")
    else:
        st.progress(1.0, text=f"Level: höchste Stufe erreicht, {LEVEL_STUFEN[-1][1]} ({punkte} EP) 👑")
    meine_boni = bonus_ep_eintraege(ich)
    if meine_boni:
        with st.expander(f"🎁 Bonus-EP vom Trainer ({bonus_ep_summe(ich)} EP)"):
            for _b in sorted(meine_boni, key=lambda x: str(x.get("datum", "")), reverse=True):
                st.markdown(f"{normalisiere_datum(_b.get('datum')) or _b.get('datum', '')} · **+{int(_b.get('ep', 0) or 0)} EP** · {esc(str(_b.get('grund', '')))}")
    quote = meine_stats["Beteiligung"]
    club_ziel = naechste_stufe(quote, CLUB_STUFEN)
    if club_ziel:
        schwelle, name, start = club_ziel
        st.progress(min(max((quote - start) / (schwelle - start), 0.0), 1.0),
                    text=f"Meilenstein: noch {schwelle - quote} Prozentpunkte Beteiligung bis zum {name} ({quote} von {schwelle} %)")
    else:
        st.progress(1.0, text=f"Meilenstein: Du bist im {CLUB_STUFEN[-1][1]} ({quote} %) 🥇")

    # Weitere Termine
    if len(meine_termine) > 1:
        st.markdown("#### Danach")
        for t in meine_termine[1:]:
            if t.get("ausgefallen"):
                zeile = f"❌ ~~{termin_kurztext(t)}~~ · fällt aus"
            else:
                zeile = f"{STATUS_SYMBOL.get(spieler_status(t, sid), '✅')} {termin_kurztext(t)}"
                if not frist_abgelaufen(t):
                    zeile += f" · Absage bis {frist_text(t)}"
            st.markdown(zeile)
        st.caption("Alle Termine und Absagen findest du im Reiter „📅 Termine“.")

    # Offene Challenges und Quizfragen
    aktive_ch = [c for c in st.session_state.data.get("challenge_pool", [])
                 if c.get("id") in st.session_state.data.get("active_challenge_ids", [])]
    erledigt_ch = ich.get("completed_challenges", [])
    offene_ch = [c for c in aktive_ch if f"ch_id_{c.get('id')}" not in erledigt_ch]
    vorhandene_q = {q.get("id") for q in st.session_state.data.get("quiz_pool", [])}
    aktive_q = [q for q in st.session_state.data.get("active_quiz_ids", []) if q in vorhandene_q]
    offene_q = [q for q in aktive_q if q not in ich.get("solved_quizzes", [])]
    if offene_ch or offene_q:
        st.markdown("#### Für dich offen")
        for c in offene_ch:
            st.markdown(f"⚡ **{esc(c.get('title', 'Challenge'))}**")
        if offene_q:
            st.markdown(f"🧩 {len(offene_q)} {'Quizfrage' if len(offene_q) == 1 else 'Quizfragen'} warten auf dich")
        st.caption("Zu finden im Reiter „🎮 Challenge & Quiz“. Jede gelöste Aufgabe bringt EP.")

# --- TAB 1: ÜBERSICHT ---
if selected_tab == "📊 Übersicht":
    st.subheader("Team-Übersicht")
    if nur_spieler:
        typen_set = set()
        for p in nur_spieler:
            for t in p.get("training", []): typen_set.add(t.get("type", "Training"))
        alle_event_typen = sorted(list(typen_set))
        if not alle_event_typen: alle_event_typen = ["Training"]
        standard_typen = [x for x in alle_event_typen if zaehlt_standardmaessig(x)] or alle_event_typen
        gewaehlte_typen = st.multiselect("Beteiligung filtern nach Event-Typ:", alle_event_typen, default=standard_typen)
        
        statistiken = [berechne_statistiken(p, gewaehlte_typen) for p in nur_spieler]
        statistiken.sort(key=lambda x: x["Beteiligung"], reverse=True)
        df = pd.DataFrame(statistiken)

        # --- TEAMWEITE BETEILIGUNG (gleiche Regeln: ab erstem Training, gewählte Event-Typen) ---
        termine = {}
        quoten_spieler = []
        for sp in nur_spieler:
            sp_da, sp_gesamt = 0, 0
            for t in ab_erstem_training(sp.get("training", [])):
                if t.get("type", "Training") not in gewaehlte_typen:
                    continue
                tag = normalisiere_datum(t.get("date"))
                if not tag:
                    continue
                eintrag = termine.setdefault(tag, {"anwesend": 0, "gesamt": 0})
                eintrag["gesamt"] += 1
                sp_gesamt += 1
                if t.get("present"):
                    eintrag["anwesend"] += 1
                    sp_da += 1
            if sp_gesamt:
                quoten_spieler.append(sp_da / sp_gesamt * 100)
        team_quote = round(sum(quoten_spieler) / len(quoten_spieler)) if quoten_spieler else 0
        anwesend_gesamt = sum(v["anwesend"] for v in termine.values())
        schnitt_anwesend = round(anwesend_gesamt / len(termine), 1) if termine else 0

        k1, k2, k3 = st.columns(3)
        k1.metric("👥 Team-Beteiligung", f"{team_quote} %", help="Durchschnitt aller Spieler über die oben gewählten Event-Typen, jeweils ab ihrem ersten Training")
        k2.metric("📅 Termine", len(termine))
        k3.metric("🙋 Ø Anwesende pro Termin", schnitt_anwesend)

        if termine:
            verlauf_df = pd.DataFrame([
                {"Datum": tag, "Anwesend": v["anwesend"], "Gesamt": v["gesamt"],
                 "Quote": round(v["anwesend"] / v["gesamt"] * 100) if v["gesamt"] else 0}
                for tag, v in sorted(termine.items())
            ]).tail(20)
            fig_team = px.line(verlauf_df, x="Datum", y="Quote", markers=True, custom_data=["Anwesend", "Gesamt"],
                               color_discrete_sequence=["#6c63d9"])
            fig_team.update_traces(hovertemplate="%{x}<br>%{y} %% anwesend (%{customdata[0]} von %{customdata[1]})<extra></extra>")
            fig_team.update_layout(xaxis_title=None, yaxis_title=None, height=260, margin=dict(l=10, r=10, t=10, b=10),
                                   plot_bgcolor="rgba(0,0,0,0)")
            fig_team.update_yaxes(range=[0, 105], ticksuffix=" %", showgrid=True, gridcolor="rgba(200,200,200,0.15)")
            fig_team.update_xaxes(type="category")
            st.markdown("<p style='text-align:center;'><b>📈 Team-Beteiligung pro Termin (letzte 20)</b></p>", unsafe_allow_html=True)
            zeige_diagramm(fig_team)
        
        # Tore, Vorlagen und Scorer werden aktuell nicht getrackt und daher nicht angezeigt
        st.dataframe(df.drop(columns=["Badges", "⚽ Tore", "🅰️ Vorlagen", "🌟 Scorer"]), column_config={
            "Nr.": st.column_config.NumberColumn("Nr.", format="%d"), "Name": st.column_config.TextColumn("Spielername"), 
            "Positionen": st.column_config.TextColumn("Positionen"), "Beteiligung": st.column_config.ProgressColumn("Beteiligung", min_value=0, max_value=100, format="%d%%"), 
            "🏃‍♂️ Spiele": st.column_config.NumberColumn("🏃‍♂️ Spiele", format="%d"), "📸 Siegerfotos": st.column_config.NumberColumn("📸 Siegerfotos", format="%d"),
            "Meilenstein": st.column_config.TextColumn("Meilenstein-Status")
        }, hide_index=True, use_container_width=True)
        
        st.divider(); st.markdown("### Der Trainings-Meilenstein-Club")
        mc1, mc2, mc3 = st.columns(3)
        with mc1:
            st.success("**🥇 Gold-Club (90%+)**")
            for s in statistiken:
                if s["Meilenstein"] == "🥇 Gold-Club": st.write(f"• {s['Name']}")
        with mc2:
            st.warning("**🥈 Silber-Club (75%+)**")
            for s in statistiken:
                if s["Meilenstein"] == "🥈 Silber-Club": st.write(f"• {s['Name']}")
        with mc3:
            st.error("**🥉 Bronze-Club (50%+)**")
            for s in statistiken:
                if s["Meilenstein"] == "🥉 Bronze-Club": st.write(f"• {s['Name']}")
        
        st.write(""); st.divider(); st.markdown("### Alsterbrüder Leaderboard")
        h_col1, h_col2, h_col3 = st.columns(3)
        top_tr = df.sort_values(by="Beteiligung", ascending=False).iloc[0]
        
        # Top-Siegerfoto Spieler berechnen
        top_winner_p = max(nur_spieler, key=lambda x: x.get("winner_pics_count", 0), default=None)
        top_winner_name = top_winner_p["name"] if top_winner_p and top_winner_p.get("winner_pics_count", 0) > 0 else "-"
        top_winner_count = top_winner_p.get("winner_pics_count", 0) if top_winner_p else 0

        h_col1, h_col2 = st.columns(2)
        h_col1.metric("🔥 Beteiligungs-König", top_tr["Name"], f"{top_tr['Beteiligung']}% Beteiligung")
        h_col2.metric("📸 Siegerfoto-King", top_winner_name, f"{top_winner_count}x auf dem Foto")

        st.write(""); st.divider(); st.markdown("### Team-Statistiken (Fokus-Ansicht)")
        fca_blue = "#6c63d9"
        fca_yellow = "#FDC300"
        fca_colors = ["#6c63d9", "#FDC300", "#312783", "#e0ad00", "#9d97ea"]
        
        df_bet_top5 = df.sort_values(by="Beteiligung", ascending=False).head(5)
        c_col1 = st.container()

        with c_col1:
            fig_bet = px.bar(df_bet_top5, x="Name", y="Beteiligung", text=df_bet_top5["Beteiligung"].apply(lambda x: f"{x}%"), color_discrete_sequence=[fca_blue])
            fig_bet.update_traces(textposition="outside")
            fig_bet.update_layout(xaxis_title=None, yaxis_title=None, margin=dict(l=10, r=10, t=10, b=10), height=280, plot_bgcolor="rgba(0,0,0,0)")
            fig_bet.update_yaxes(showgrid=True, gridcolor="rgba(200,200,200,0.15)", range=[0, 110])
            st.markdown("<p style='text-align:center;'><b>📈 Beteiligung (Top 5)</b></p>", unsafe_allow_html=True)
            zeige_diagramm(fig_bet)
            
    else: st.info("Keine Spieler im Kader.")

# --- 📜 TAB 1.5: TEAM-DNA ---
if selected_tab == "📜 Team-DNA":
    st.subheader("Team-DNA & Leitprinzipien")
    st.caption("Unsere gemeinsamen Taktikregeln, Werthaltungen und positionsspezifischen Aufgaben!")
    
    prinzipien = st.session_state.data.get("principles", [])
    
    def render_prinzip_card(p):
        pos_list = p.get("positions", ["Alle"])
        pos_str = ", ".join(pos_list) if isinstance(pos_list, list) else str(pos_list)
        
        with st.container(border=True):
            col_t1, col_t2 = st.columns([3, 1])
            with col_t1:
                st.markdown(f"#### {p['title']}")
            with col_t2:
                if pos_str != "Alle":
                    st.caption(f"📍 Positionen: **{pos_str}**")
            st.write(p["desc"])

    dna_tab1, dna_tab2, dna_tab3 = st.tabs([
        "⚽ Auf dem Platz (Taktik)", 
        "🧠 Neben dem Platz (Einstellung)", 
        "📍 Positionsspezifische Aufgaben"
    ])
    
    with dna_tab1:
        kat_platz = [p for p in prinzipien if p.get("category") == "⚽ Auf dem Platz (Taktik)" or ("Auf dem Platz" in p.get("category", "") and "Neben" not in p.get("category", ""))]
        if not kat_platz: st.info("Noch keine taktischen Prinzipien hinterlegt.")
        for p in kat_platz: render_prinzip_card(p)

    with dna_tab2:
        kat_geist = [p for p in prinzipien if p.get("category") == "🧠 Neben dem Platz (Einstellung)" or "Neben dem Platz" in p.get("category", "") or "Einstellung" in p.get("category", "")]
        if not kat_geist: st.info("Noch keine Einstellungs-Prinzipien hinterlegt.")
        for p in kat_geist: render_prinzip_card(p)

    with dna_tab3:
        kat_pos = [p for p in prinzipien if p.get("category") == "📍 Positionsspezifisch" or "Position" in p.get("category", "")]
        if not kat_pos: 
            st.info("Noch keine positionsspezifischen Aufgaben hinterlegt.")
        else:
            selected_pos = st.selectbox("Position filtern:", ["Alle Positionen"] + POSITIONS)
            
            if selected_pos == "Alle Positionen":
                gefilderte_pos_p = kat_pos
            else:
                gefilderte_pos_p = [p for p in kat_pos if selected_pos in p.get("positions", []) or "Alle" in p.get("positions", [])]
            
            if not gefilderte_pos_p:
                st.info(f"Keine spezifischen Prinzipien für Position '{selected_pos}' gefunden.")
            else:
                for p in gefilderte_pos_p: render_prinzip_card(p)

    if is_trainer:
        st.divider()
        st.markdown("### Trainer-Verwaltung: Team-DNA bearbeiten")
        
        tr_p1, tr_p2, tr_p3, tr_p4, tr_p5 = st.tabs([
            "➕ Neues Prinzip hinzufügen", 
            "✏️ Prinzip bearbeiten", 
            "🔃 Reihenfolge ändern",
            "🗑️ Prinzip löschen",
            "💾 Backup & Wiederherstellung"
        ])
        
        CAT_OPTIONS = ["⚽ Auf dem Platz (Taktik)", "🧠 Neben dem Platz (Einstellung)", "📍 Positionsspezifisch"]

        with tr_p1:
            with st.form("add_principle_form"):
                p_title = st.text_input("Name des Prinzips (z.B. '⚡ 5-Sekunden-Gegenpressing'):")
                p_cat = st.selectbox("Kategorie:", CAT_OPTIONS)
                p_pos = st.multiselect("Betroffene Positionen (leer lassen = für ALLE Positionen):", POSITIONS, default=[])
                p_desc = st.text_area("Kurze, knackige Erklärung für die Jungs:")
                
                if st.form_submit_button("💾 In die Team-DNA aufnehmen", type="primary"):
                    if not p_title.strip() or not p_desc.strip():
                        st.error("Titel und Beschreibung dürfen nicht leer sein!")
                    else:
                        neue_id = max([p["id"] for p in prinzipien] + [0]) + 1
                        neues_objekt = {
                            "id": neue_id,
                            "title": p_title.strip(),
                            "category": p_cat,
                            "positions": p_pos if p_pos else ["Alle"],
                            "desc": p_desc.strip()
                        }
                        
                        prinzipien_pool = st.session_state.data.get("principles", [])
                        prinzipien_pool.append(neues_objekt)
                        st.session_state.data["principles"] = prinzipien_pool
                        
                        if speichere_daten(st.session_state.data):
                            st.toast("🎉 Prinzip erfolgreich gespeichert!", icon="💾")
                        st.rerun()

        with tr_p2:
            prinzipien_pool = st.session_state.data.get("principles", [])
            if not prinzipien_pool:
                st.info("Keine Prinzipien zum Bearbeiten vorhanden.")
            else:
                p_options = {f"[{p['id']}] {p['title']} ({p.get('category', '-')})": p["id"] for p in prinzipien_pool}
                sel_p_label = st.selectbox("Wähle ein Prinzip zum Bearbeiten aus:", list(p_options.keys()))
                sel_p_id = p_options[sel_p_label]
                edit_p = next((x for x in prinzipien_pool if x["id"] == sel_p_id), None)
                
                if edit_p:
                    with st.form("edit_principle_form"):
                        e_title = st.text_input("Titel anpassen:", value=edit_p.get("title", ""))
                        cur_cat_idx = CAT_OPTIONS.index(edit_p["category"]) if edit_p.get("category") in CAT_OPTIONS else 0
                        e_cat = st.selectbox("Kategorie anpassen:", CAT_OPTIONS, index=cur_cat_idx)
                        cur_pos = edit_p.get("positions", ["Alle"])
                        default_pos_selection = [x for x in cur_pos if x in POSITIONS]
                        e_pos = st.multiselect("Positionen anpassen (leer = für ALLE):", POSITIONS, default=default_pos_selection)
                        e_desc = st.text_area("Beschreibung anpassen:", value=edit_p.get("desc", ""), height=100)
                        
                        if st.form_submit_button("💾 Änderungen speichern", type="primary"):
                            edit_p["title"] = e_title.strip()
                            edit_p["category"] = e_cat
                            edit_p["positions"] = e_pos if e_pos else ["Alle"]
                            edit_p["desc"] = e_desc.strip()
                            if speichere_daten(st.session_state.data):
                                st.toast("🎉 Prinzip aktualisiert!", icon="✏️")
                            st.rerun()

        with tr_p3:
            st.markdown("##### Reihenfolge der Prinzipien verschieben")
            prinzipien_pool = st.session_state.data.get("principles", [])
            if not prinzipien_pool:
                st.info("Keine Prinzipien vorhanden.")
            else:
                for idx, p in enumerate(prinzipien_pool):
                    with st.container(border=True):
                        c_num, c_title, c_up, c_down = st.columns([1, 6, 1, 1])
                        c_num.markdown(f"**#{idx + 1}**")
                        pos_info = ", ".join(p.get("positions", ["Alle"]))
                        c_title.markdown(f"**{p['title']}** (`{p.get('category', '-')}` | `{pos_info}`)")
                        
                        if idx > 0:
                            if c_up.button("⬆️", key=f"p_up_{p['id']}_{idx}"):
                                prinzipien_pool[idx], prinzipien_pool[idx - 1] = prinzipien_pool[idx - 1], prinzipien_pool[idx]
                                st.session_state.data["principles"] = prinzipien_pool
                                speichere_daten(st.session_state.data)
                                st.rerun()
                        
                        if idx < len(prinzipien_pool) - 1:
                            if c_down.button("⬇️", key=f"p_down_{p['id']}_{idx}"):
                                prinzipien_pool[idx], prinzipien_pool[idx + 1] = prinzipien_pool[idx + 1], prinzipien_pool[idx]
                                st.session_state.data["principles"] = prinzipien_pool
                                speichere_daten(st.session_state.data)
                                st.rerun()

        with tr_p4:
            prinzipien_pool = st.session_state.data.get("principles", [])
            st.markdown("##### Einzelne oder ALLE Prinzipien löschen:")
            alle_prinzipien_ok = st.checkbox("Ich bin sicher, dass ALLE Prinzipien gelöscht werden sollen", key="confirm_del_all_principles")
            if st.button("💥 Alle aktuellen Prinzipien auf einmal löschen (Leerer Neustart)", type="secondary", disabled=not alle_prinzipien_ok):
                st.session_state.data["principles"] = []
                if speichere_daten(st.session_state.data):
                    st.toast("🔥 Alle Prinzipien gelöscht!")
                st.rerun()

            st.write("---")
            for p in prinzipien_pool:
                col_d1, col_d2 = st.columns([4, 1])
                pos_info = ", ".join(p.get("positions", ["Alle"]))
                col_d1.write(f"**[{p['id']}] {p['title']}** (`{p.get('category','-')}` | `{pos_info}`)")
                if bestaetige_loeschen(f"del_p_{p['id']}", "🗑️ Löschen", col_d2):
                    st.session_state.data["principles"] = [x for x in prinzipien_pool if x["id"] != p["id"]]
                    if speichere_daten(st.session_state.data):
                        st.toast("🗑️ Prinzip gelöscht!")
                    st.rerun()

        with tr_p5:
            st.markdown("##### Datenbank-Sicherung (JSON Export & Import)")
            json_str = json.dumps(st.session_state.data, indent=4, ensure_ascii=False)
            st.download_button(
                label="📥 Aktuellen Datenstand herunterladen (.json)",
                data=json_str,
                file_name=f"alsterbrueder_backup_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json",
                type="primary"
            )
            st.write("")
            uploaded_backup = st.file_uploader("📤 Backup-Datei hochladen (.json Wiederherstellung)", type=["json"])
            if uploaded_backup is not None:
                if st.button("🔥 Backup jetzt einspielen & überschreiben"):
                    try:
                        restored_data = json.load(uploaded_backup)
                        st.session_state.data = restored_data
                        speichere_daten(restored_data)
                        st.success("🎉 Backup erfolgreich eingespielt!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Fehler beim Laden des Backups: {e}")

# --- 📐 TAB 1.8: STANDARDS & TAKTIKBOARD ---
if selected_tab == "📐 Standards":
    st.subheader("Standards & Taktikboard")
    st.caption("Unsere einstudierten Ecken, Freistöße und Einwürfe auf einen Blick!")
    
    standards_list = st.session_state.data.get("standards", [])
    filter_type = st.selectbox("Nach Typ filtern:", ["Alle Typen", "Ecke Links", "Ecke Rechts", "Freistoß", "Einwurf"])
    gefilderte_st = standards_list if filter_type == "Alle Typen" else [s for s in standards_list if s.get("type") == filter_type]
    
    if not gefilderte_st:
        st.info("Noch keine Standard-Varianten hinterlegt.")
    else:
        for s in gefilderte_st:
            with st.container(border=True):
                col_info, col_img = st.columns([1, 1])
                with col_info:
                    st.markdown(f"### {s['title']}")
                    st.caption(f"📌 Typ: **{s.get('type', '-')}** | 🗣️ Rufsignal: **{s.get('signal', 'Keins')}**")
                    st.markdown(f"**🛠️ Ablauf & Aufgaben:**\n{s.get('desc', '-')}")
                with col_img:
                    if s.get("image"):
                        st.image(f"data:image/png;base64,{s['image']}", caption="Taktik-Skizze", use_container_width=True)
                    else:
                        st.info("Keine Taktik-Skizze hinterlegt.")

    if is_trainer:
        st.divider()
        st.markdown("### Trainer-Verwaltung: Standards zeichnen & verwalten")
        st_tr1, st_tr2 = st.tabs(["✏️ Neue Variante zeichnen", "🗑️ Variante löschen"])
        
        with st_tr1:
            st.markdown("##### Neue Standard-Variante anlegen")
            s_title = st.text_input("Name der Variante (z.B. 'Ecke Kurz - Alpha'):", key="std_title")
            c_s1, c_s2 = st.columns(2)
            s_type = c_s1.selectbox("Typ:", ["Ecke Links", "Ecke Rechts", "Freistoß", "Einwurf"], key="std_type")
            s_signal = c_s2.text_input("Signal / Rufwort (z.B. 'Rechte Hand hoch'):", key="std_signal")
            s_desc = st.text_area("Laufwege & Aufgaben (Wer läuft wohin?):", key="std_desc")
            
            st.markdown("---")
            st.markdown("##### Taktik-Spielfeld & Zeichenbrett")
            
            render_html5_taktikboard()

            st.write("")
            st.info("💡 **Tipp:** Wenn du fertig gezeichnet hast, klicke oben im Board auf '📸 Skizze als Bild speichern' und lade das Bild hier hoch:")
            uploaded_sketch = st.file_uploader("📸 Heruntergeladene Taktikskizze hier hochladen:", type=["png", "jpg", "jpeg"], key="std_sketch_upload")

            if st.button("💾 Standard-Variante dauerhaft speichern", type="primary"):
                if not s_title.strip():
                    st.error("Bitte gib der Variante einen Namen!")
                else:
                    img_b64_to_save = ""
                    if uploaded_sketch is not None:
                        img_bytes = uploaded_sketch.read()
                        img_b64_to_save = base64.b64encode(img_bytes).decode("utf-8")
                        
                    neue_id = max([s["id"] for s in standards_list] + [0]) + 1
                    neues_std = {
                        "id": neue_id,
                        "title": s_title.strip(),
                        "type": s_type,
                        "signal": s_signal.strip(),
                        "desc": s_desc.strip(),
                        "image": img_b64_to_save
                    }
                    
                    standards_pool = st.session_state.data.get("standards", [])
                    standards_pool.append(neues_std)
                    st.session_state.data["standards"] = standards_pool
                    
                    if speichere_daten(st.session_state.data):
                        st.toast("🎉 Standard-Variante gesichert!", icon="📐")
                    st.rerun()

        with st_tr2:
            st.markdown("##### Bestehende Standard-Varianten löschen:")
            if not standards_list:
                st.info("Keine Varianten vorhanden.")
            else:
                for s in standards_list:
                    col_sa, col_sb = st.columns([4, 1])
                    col_sa.write(f"**[{s['id']}] {s['title']}** (`{s.get('type', '-')}` | Signal: `{s.get('signal', '-')}`)")
                    if bestaetige_loeschen(f"del_std_{s['id']}", "🗑️ Löschen", col_sb):
                        st.session_state.data["standards"] = [x for x in standards_list if x["id"] != s["id"]]
                        if speichere_daten(st.session_state.data):
                            st.toast("🗑️ Variante gelöscht!")
                        st.rerun()

# --- 🔍 TAB 2: SPIELER-PROFILE (FUT + RADAR-CHART + BADGES + FORMKURVE) ---
if selected_tab == "🔍 Spieler-Profile" and is_trainer:
    st.subheader("Spieler-Profile")
    if not nur_spieler:
        st.info("Keine Spieler im Kader hinterlegt.")
    else:
        spieler_namen = sorted([p["name"] for p in nur_spieler])
        selected_player_name = st.selectbox("Wähle einen Spieler aus der U13:", spieler_namen)
        
        p = next(x for x in nur_spieler if x["name"] == selected_player_name)
        stats = berechne_statistiken(p)

        # Nächster Termin dieses Spielers mit Absagefrist
        _profil_termine = kommende_termine_fuer_spieler(p["id"], anzahl=1)
        with st.container(border=True):
            if _profil_termine:
                _pt = _profil_termine[0]
                _pt_status = spieler_status(_pt, p["id"])
                _status_text = {"zu": "dabei", "vielleicht": "vielleicht", "ab": "abgesagt", "unentschuldigt": "unentschuldigt"}.get(_pt_status, "")
                if _pt.get("ausgefallen"):
                    st.markdown(f"📅 **Nächster Termin:** ~~{termin_kurztext(_pt)}~~ · ❌ fällt aus")
                else:
                    st.markdown(f"📅 **Nächster Termin:** {termin_kurztext(_pt)} · {STATUS_SYMBOL.get(_pt_status, '')} {_status_text}")
                    zeige_absage_countdown(_pt)
                    if logged_in_player and str(logged_in_player["id"]) == str(p["id"]) and not is_trainer:
                        st.caption("Zu- oder absagen kannst du auf deiner Startseite „🏠 Mein Bereich“ oder im Reiter „📅 Termine“.")
            else:
                st.markdown("📅 **Nächster Termin:** keiner eingetragen")

        # Nachvollziehbarkeit: welche Termine fließen in die Beteiligung ein?
        with st.expander("🔎 Wie wird die Beteiligung berechnet?"):
            alle_termine = p.get("training", [])
            gezaehlt = ab_erstem_training(alle_termine)
            gezaehlt_ids = {id(t) for t in gezaehlt}
            if gezaehlt and len(gezaehlt) < len(alle_termine):
                start = min(normalisiere_datum(t.get("date")) for t in gezaehlt if normalisiere_datum(t.get("date")))
                st.caption(f"Gezählt wird ab der ersten Anwesenheit am {start}. Termine davor werden nicht mitgerechnet.")
            anw_n = sum(1 for t in gezaehlt if t.get("present"))
            st.caption(f"Gezählt: {anw_n} von {len(gezaehlt)} Terminen anwesend (alle Event-Typen).")
            termin_df = pd.DataFrame([{
                "Datum": normalisiere_datum(t.get("date")),
                "Datum (Original)": str(t.get("date", "")),
                "Typ": str(t.get("type", "")),
                "Anwesend": "✅" if t.get("present") else "❌",
                "📸 Siegerfoto": "🏆 Ja" if t.get("siegerfoto") else "",
            } for t in alle_termine])
            if not termin_df.empty:
                st.dataframe(termin_df.sort_values("Datum", ascending=False), hide_index=True, use_container_width=True)
            else:
                st.info("Für diesen Spieler sind keine Termine gespeichert.")
        
        fut = berechne_fut_karte(p, stats)
        card_html = fut["card_html"]

        c_card, c_right = st.columns([1, 2])
        with c_card:
            zeige_html(card_html, height=380, auto_hoehe=True)
            st.markdown("##### Erfolge & Auszeichnungen:")
            if stats["Badges"]:
                st.write(" ".join([f"`{b}`" for b in stats["Badges"]]))
            else: st.caption("Noch keine Spezial-Badges freigeschaltet.")
            _ep_gesamt = gesamt_ep(p)
            st.info(f"**Alsterbrüder-Rang:** {berechne_level(_ep_gesamt)} (`{_ep_gesamt} EP`, davon {anwesenheits_ep(p)} aus Trainings)")
            _p_bonus = skill_bonus(p)
            if any(_p_bonus.values()):
                st.caption("⭐ Verteilte Skillpunkte: " + ", ".join(f"{SKILL_ANZEIGE[k]} +{v}" for k, v in _p_bonus.items() if v)
                           + f" ({int(p.get('ep_verteilt', 0) or 0)} EP eingelöst)")
            if is_trainer:
                with st.expander("🧮 EP-Berechnung im Detail (nur Trainer)"):
                    st.dataframe(pd.DataFrame(ep_aufschluesselung(p)), hide_index=True, use_container_width=True,
                                 column_config={"EP": st.column_config.NumberColumn("EP", format="%d")})
                    st.caption("Anwesenheits-EP zählen nur Trainings (keine Spiele, keine Events): Jedes besuchte Training zählt mit der Trainingsquote, die der Spieler an dem Tag hatte. "
                               "Challenges und Quiz sind mit ihren aktuellen Punkten aus dem Katalog bewertet.")

                # Bonus-EP mit Grund vergeben (z. B. spontan nach einem Training)
                _pid_b = str(p["id"])
                with st.expander(f"🎁 Bonus-EP vergeben (nur Trainer) · bisher {bonus_ep_summe(p)} EP"):
                    with st.form(f"bonus_ep_form_{_pid_b}", clear_on_submit=True):
                        _b1, _b2 = st.columns([1, 2])
                        _b_ep = _b1.number_input("EP", min_value=1, max_value=100, value=5, step=1)
                        _b_datum = _b2.date_input("Datum", value=jetzt_hamburg().date(), format="DD.MM.YYYY")
                        _b_grund = st.text_input("Grund (Pflichtfeld)", placeholder="z. B. Super Einsatz im Training", max_chars=120)
                        if st.form_submit_button("🎁 EP vergeben", type="primary"):
                            if not _b_grund.strip():
                                st.error("Bitte einen Grund eintragen.")
                            else:
                                p.setdefault("bonus_ep", []).append({"datum": _b_datum.strftime("%Y-%m-%d"), "ep": int(_b_ep), "grund": _b_grund.strip()})
                                if speichere_daten(st.session_state.data):
                                    st.toast(f"🎁 {int(_b_ep)} EP für {p['name']} gespeichert.", icon="✅")
                                st.rerun()
                    _b_liste = bonus_ep_eintraege(p)
                    if _b_liste:
                        st.markdown("**Bisherige Bonus-EP:**")
                        for _b_idx, _b in sorted(enumerate(_b_liste), key=lambda x: str(x[1].get("datum", "")), reverse=True):
                            _bc1, _bc2 = st.columns([4, 1])
                            _bc1.markdown(f"{normalisiere_datum(_b.get('datum')) or _b.get('datum', '')} · **+{int(_b.get('ep', 0) or 0)} EP** · {esc(str(_b.get('grund', '')))}")
                            if bestaetige_loeschen(f"del_bonus_{_pid_b}_{_b_idx}", "🗑️", _bc2):
                                p["bonus_ep"].remove(_b)
                                if speichere_daten(st.session_state.data):
                                    st.toast("Bonus-EP gelöscht.", icon="🗑️")
                                st.rerun()

                # Skillpunkte durch den Trainer verteilen, umverteilen oder zurückgeben
                _t_bonus = skill_bonus(p)
                _t_vergeben = sum(_t_bonus.values())
                _t_frei = freie_skillpunkte(p)
                _t_max = _t_vergeben + _t_frei
                _pid = str(p["id"])
                with st.expander(f"⭐ Skillpunkte verwalten (nur Trainer) · {_t_vergeben} vergeben, {_t_frei} frei"):
                    st.caption(f"Hier stellst du die Bonuspunkte je Skill direkt ein (je {EP_PRO_SKILLPUNKT} EP = 1 Punkt). "
                               f"Höher setzen verteilt freie Punkte, niedriger setzen gibt sie dem Spieler zurück, sodass er sie selbst neu verteilen kann. "
                               f"Insgesamt sind höchstens {_t_max} Punkte möglich.")
                    with st.form(f"trainer_ep_{_pid}"):
                        _t_spalten = st.columns(3)
                        _t_neu = {}
                        for i, (k, lbl, wert) in enumerate(zip(SKILL_SCHLUESSEL, fut["labels"], fut["werte"])):
                            _t_neu[k] = _t_spalten[i % 3].number_input(f"{lbl} (Karte jetzt {wert}, Bonus {_t_bonus[k]})", min_value=0,
                                                                         max_value=max(_t_max, _t_bonus[k]), value=_t_bonus[k], step=1,
                                                                         key=f"t_ep_{k}_{_pid}")
                        _t_b1, _t_b2 = st.columns(2)
                        _t_speichern = _t_b1.form_submit_button("💾 Skillpunkte speichern", type="primary")
                        _t_alles_zurueck = _t_b2.form_submit_button("↩️ Alle Punkte dem Spieler zurückgeben")
                    if _t_speichern or _t_alles_zurueck:
                        _t_ziel = {k: 0 for k in SKILL_SCHLUESSEL} if _t_alles_zurueck else {k: int(v) for k, v in _t_neu.items()}
                        _t_summe = sum(_t_ziel.values())
                        if _t_summe > _t_max:
                            st.error(f"Das sind {_t_summe} Punkte, möglich sind höchstens {_t_max}.")
                        else:
                            p["skill_bonus"] = _t_ziel
                            p["ep_verteilt"] = _t_summe * EP_PRO_SKILLPUNKT
                            if speichere_daten(st.session_state.data):
                                st.toast(f"⭐ Skillpunkte von {p['name']} gespeichert ({_t_summe} vergeben).", icon="✅")
                            for k in SKILL_SCHLUESSEL:
                                st.session_state.pop(f"t_ep_{k}_{_pid}", None)
                            st.rerun()

        with c_right:
            st.markdown("### Skill-Profile vs. Team-Durchschnitt")
            zeige_fut_radar(p, fut)
            
            st.markdown("### Formkurve (Letzte 5 Einheiten)")
            # Nur echte Trainingseinheiten filtern
            tr_history = [t for t in p.get("training", []) if str(t.get("type", "")).strip().lower() == "training"]
            if tr_history:
                # Nach Datum sortieren, um chronologische Fehler aus dem Import auszugleichen
                tr_history_sorted = sorted(tr_history, key=lambda x: x.get("date", ""))
                last_5 = tr_history_sorted[-5:]
                
                chart_data = pd.DataFrame({
                    "Datum": [t.get("date", f"E-{i+1}") for i, t in enumerate(last_5)],
                    "Status": [100 if t["present"] else 0 for t in last_5]
                })
                fig_curve = px.line(chart_data, x="Datum", y="Status", markers=True, color_discrete_sequence=["#6c63d9"])
                fig_curve.update_layout(yaxis=dict(title=None, tickmode="array", tickvals=[0, 100], ticktext=["Abwesend ❌", "Anwesend ⚽"], range=[-15, 115]), xaxis_title=None, height=180, plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0,r=0,t=10,b=0))
                zeige_diagramm(fig_curve)
            else: st.caption("Noch keine Trainingsdaten geloggt.")

# --- TAB 3: SPIELÜBERSICHT ---
if selected_tab == "📖 Spielübersicht":
    st.subheader("Spielübersicht")
    spiele_set = set()
    for p in st.session_state.data["players"]:
        for m in p.get("matches", []):
            if m.get("opponent", "Unbekannt") != "Unbekannt": spiele_set.add((m.get("date", "Unbekannt"), m.get("opponent", "Unbekannt"), m.get("type", "Spiel")))
    spiele_liste = sorted(list(spiele_set), key=lambda x: x[0], reverse=True)
    
    if not spiele_liste: st.info("Es wurden noch keine detaillierten Spiele geloggt.")
    else:
        gewaehltes_spiel_idx = st.selectbox("Wähle ein Match aus:", range(len(spiele_liste)), format_func=lambda i: f"📅 {spiele_liste[i][0]} | [{spiele_liste[i][2]}] gegen {spiele_liste[i][1]}")
        sel_datum, sel_gegner, sel_art = spiele_liste[gewaehltes_spiel_idx]
        sel_res_blau, sel_res_gelb = ["-"]*4, ["-"]*4
        for p in st.session_state.data["players"]:
            p_match = next((m for m in p.get("matches", []) if m.get("date") == sel_datum and m.get("opponent") == sel_gegner), None)
            if p_match:
                sel_res_blau = p_match.get("team_blau_results", p_match.get("team_a_results", ["-"]*4))
                sel_res_gelb = p_match.get("team_gelb_results", p_match.get("team_b_results", ["-"]*4))
                break
        st.divider(); st.markdown(f"### {sel_art} gegen **{sel_gegner}**\nSpieltag vom: **{sel_datum}**")
        res_col1, res_col2 = st.columns(2)
        with res_col1:
            st.markdown("<div style='color:#3b82f6; font-weight:bold; margin-bottom:5px;'>🔵 Team Blau (4 Spiele):</div>", unsafe_allow_html=True)
            txt_blau = " | ".join([f'<b>Sp. {i+1}:</b> {esc(r)}' for i, r in enumerate(sel_res_blau)])
            st.markdown(f"<div style='background-color:rgba(59,130,246,0.10); border:1px solid rgba(59,130,246,0.35); padding:8px 12px; border-radius:10px;'>{txt_blau}</div>", unsafe_allow_html=True)
        with res_col2:
            st.markdown("<div style='color:#d99a00; font-weight:bold; margin-bottom:5px;'>🟡 Team Gelb (4 Spiele):</div>", unsafe_allow_html=True)
            txt_gelb = " | ".join([f'<b>Sp. {i+1}:</b> {esc(r)}' for i, r in enumerate(sel_res_gelb)])
            st.markdown(f"<div style='background-color:rgba(253,195,0,0.12); border:1px solid rgba(253,195,0,0.45); padding:8px 12px; border-radius:10px;'>{txt_gelb}</div>", unsafe_allow_html=True)
        match_details = []
        for p in nur_spieler:
            p_match = next((m for m in p.get("matches", []) if m.get("date") == sel_datum and m.get("opponent") == sel_gegner), None)
            if p_match:
                t_val = p_match.get("team", "Blau" if p_match.get("played", True) else "Abwesend")
                lbl = "🔵 Team Blau" if t_val == "Blau" else ("🟡 Team Gelb" if t_val == "Gelb" else ("🔄 Ersatzbank" if t_val == "Ersatz" else "❌ Nicht im Kader"))
                match_details.append({"Nr.": int(p["number"]) if str(p["number"]).isdigit() else None, "Name": p["name"], "Team / Status": lbl})
        if match_details:
            df_details = pd.DataFrame(match_details).sort_values(by=["Team / Status", "Nr."], ascending=[True, True], na_position="last").reset_index(drop=True)
            st.write("")
            c1, c2 = st.columns(2)
            c1.metric("Spieler aktiv", (df_details["Team / Status"] != "❌ Nicht im Kader").sum())
            st.dataframe(df_details, column_config={"Nr.": st.column_config.NumberColumn("Nr.", format="%d"), "Name": st.column_config.TextColumn("Spielername"), "Team / Status": st.column_config.TextColumn("Einteilung")}, hide_index=True, use_container_width=True)

# --- TAB 3.5: CHALLENGE & TAKTIK-QUIZ (INKLUSIVE ECHTER GEMINI KI) ---
if selected_tab == "🎮 Challenge & Quiz":
    st.subheader("Challenges & Taktik-Quiz")
    c_sub1, c_sub2 = st.tabs(["⚡ Wochen-Challenge", "🧩 Taktik-Quiz"])
    
    with c_sub1:
        challenge_katalog = st.session_state.data.get("challenge_pool", [])
        
        # Daten-Migration zur Laufzeit abfangen
        if "active_challenge_ids" not in st.session_state.data:
            alt_id = st.session_state.data.get("active_challenge_id")
            active_ch_ids = [alt_id] if alt_id is not None else []
        else:
            active_ch_ids = st.session_state.data.get("active_challenge_ids", [])
            
        aktive_challenges = [c for c in challenge_katalog if c["id"] in active_ch_ids]
        
        if aktive_challenges:
            st.markdown("### Aktuelle Wochen-Aufgaben")
            for c in aktive_challenges:
                st.info(f"**{c['title']}**\n\nBelohnung: `+{c.get('points', 25)} EP`")
        else:
            st.info("Aktuell ist keine Challenge aktiv. Pause für diese Woche!")

        if is_trainer:
            st.markdown("---")
            st.markdown("#### Trainer-Verwaltung für Wochen-Challenges")
            ch_tr_1, ch_tr_2, ch_tr_3, ch_tr_4 = st.tabs([
                "🗓️ Wochen-Challenge aus Katalog wählen", 
                "🤖 Live Gemini-KI nach Ideen fragen",
                "✏️ Neue Challenge manuell erstellen", 
                "🗂️ Challenge-Katalog verwalten"
            ])
            
            with ch_tr_1:
                st.markdown("##### Aktive Wochen-Challenges festlegen")
                if not challenge_katalog: st.warning("Katalog ist leer.")
                else:
                    # Anzeige ohne Nummern und ohne Wochen-Zähler; intern wird weiter über die ID gearbeitet
                    ch_titel = {c["id"]: f"{c['title']} ({c.get('points', 25)} EP)" for c in challenge_katalog}
                    gewaehlte_ch_ids = st.multiselect(
                        "Wähle aktive Challenges aus deinem Katalog (leer lassen für keine):", 
                        options=list(ch_titel.keys()),
                        default=[i for i in ch_titel if i in active_ch_ids],
                        format_func=lambda i: ch_titel.get(i, str(i)),
                    )
                    
                    if st.button("💾 Ausgewählte Challenges für die Woche freischalten", type="primary"):
                        neue_aktive_ids = list(gewaehlte_ch_ids)
                        st.session_state.data["active_challenge_ids"] = neue_aktive_ids
                        
                        for n_id in neue_aktive_ids:
                            c_obj = next((x for x in challenge_katalog if x["id"] == n_id), None)
                            if c_obj and n_id not in active_ch_ids: # Zähler nur erhöhen wenn frisch aktiviert
                                c_obj["used_count"] = c_obj.get("used_count", 0) + 1
                                
                        if speichere_daten(st.session_state.data):
                            st.success(f"Erfolgreich {len(neue_aktive_ids)} Challenges für die Woche aktiviert!")
                        st.rerun()

            with ch_tr_2:
                st.markdown("##### Echte Google Gemini-KI um neue Challenges bitten")
                if gemini_key:
                    st.caption("🟢 Live Gemini KI aktiv & einsatzbereit")
                else:
                    st.warning("⚠️ Kein Gemini API Key hinterlegt.")
                    
                ch_thema = st.selectbox("Kategorie für die KI:", ["Technik & Ballgefühl", "Kondition & Schnelligkeit", "Teamgeist & Ernährung", "Torschuss & Abschluss", "Passend zu unseren Prinzipien & Übungen"])
                st.caption("Die KI berücksichtigt automatisch eure Team-Prinzipien und passende Übungen aus der Sammlung.")
                
                if st.button("✨ Live Gemini-KI nach 2 frischen Challenges fragen"):
                    gem_res = generiere_echte_ki_challenges(
                        ch_thema, gemini_key,
                        prinzipien=st.session_state.data.get("principles", []),
                        uebungen=st.session_state.data.get("exercises", []))
                    if gem_res:
                        st.session_state.fresh_gemini_challenges = gem_res
                        st.toast("Echte KI-Challenges empfangen!")

                if "fresh_gemini_challenges" in st.session_state and st.session_state.fresh_gemini_challenges:
                    st.markdown("---")
                    st.markdown("**Die KI schlägt vor:**")
                    for idx, ki_c in enumerate(st.session_state.fresh_gemini_challenges):
                        # Defensive Aufstellung: Falls die KI einen anderen Key-Namen erfindet
                        c_title = ki_c.get('title', ki_c.get('aufgabe', ki_c.get('name', 'Taktik-Challenge')))
                        c_points = int(ki_c.get('points', ki_c.get('punkte', CHALLENGE_EP_STANDARD)))
                        
                        c_bezug = str(ki_c.get('bezug', '') or '').strip()
                        bezug_zeile = f"\n\n• **Bezug:** {c_bezug}" if c_bezug and c_bezug != "-" else ""
                        st.info(f"**Aufgabe:** {c_title}\n\n• **Belohnung:** `{c_points} EP`{bezug_zeile}")
                        if st.button("➕ Challenge dauerhaft in den Katalog übernehmen", key=f"add_gem_c_{idx}"):
                            neue_id = max([c["id"] for c in challenge_katalog] + [0]) + 1
                            challenge_katalog.append({"id": neue_id, "title": c_title, "points": c_points, "used_count": 0})
                            st.session_state.data["challenge_pool"] = challenge_katalog
                            if speichere_daten(st.session_state.data):
                                st.success("Challenge in deinen Katalog gespeichert!")
                            st.rerun()

            with ch_tr_3:
                st.markdown("##### Eigenen Challenge-Entwurf erstellen")
                with st.form("neue_ch_form"):
                    m_title = st.text_input("Aufgabe für die Jungs (z.B. '100x Ball hochhalten'):")
                    m_pts = st.number_input("Punkte (EP):", min_value=5, max_value=100, value=CHALLENGE_EP_STANDARD)
                    if st.form_submit_button("💾 Im Katalog speichern", type="primary"):
                        if not m_title.strip(): st.error("Titel fehlt!")
                        else:
                            neue_id = max([c["id"] for c in challenge_katalog] + [0]) + 1
                            challenge_katalog.append({"id": neue_id, "title": m_title.strip(), "points": int(m_pts), "used_count": 0})
                            st.session_state.data["challenge_pool"] = challenge_katalog
                            if speichere_daten(st.session_state.data):
                                st.success("Neue Challenge im Katalog gespeichert!")
                            st.rerun()

            with ch_tr_4:
                st.markdown("##### Gesamter Challenge-Katalog:")
                if not challenge_katalog:
                    st.write("Dein Katalog ist leer.")
                else:
                    for c in challenge_katalog:
                        is_active = " (🟢 AKTUELL AKTIV)" if c["id"] in active_ch_ids else ""
                        
                        with st.expander(f"✏️ {c['title']} {is_active} ({c.get('points',25)} EP)"):
                            with st.form(f"edit_c_form_{c['id']}"):
                                e_title = st.text_input("Aufgabe anpassen:", value=c['title'])
                                e_pts = st.number_input("Punkte (EP):", min_value=5, max_value=100, value=int(c.get('points', 25)))
                                
                                if st.form_submit_button("💾 Änderungen speichern", type="primary"):
                                    c['title'] = e_title.strip()
                                    c['points'] = int(e_pts)
                                    if speichere_daten(st.session_state.data):
                                        st.toast("🎉 Challenge erfolgreich aktualisiert!", icon="✏️")
                                    st.rerun()
                                    
                            if bestaetige_loeschen(f"del_c_{c['id']}", "🗑️ Challenge aus Katalog löschen"):
                                st.session_state.data["challenge_pool"] = [x for x in challenge_katalog if x["id"] != c["id"]]
                                st.session_state.data["active_challenge_ids"] = [x for x in active_ch_ids if x != c["id"]]
                                if speichere_daten(st.session_state.data):
                                    st.success("Challenge gelöscht!")
                                st.rerun()

        if logged_in_player and aktive_challenges:
            st.divider()
            st.markdown(f"**Hi {logged_in_player['name']}, hake hier deine geschafften Challenges ab:**")
            
            alle_geschafft = True
            for c in aktive_challenges:
                c_id_key = f"ch_id_{c['id']}"
                already_done = c_id_key in logged_in_player.get("completed_challenges", [])
                
                if already_done:
                    st.success(f"✅ **{c['title']}** – Erfolgreich abgehakt!")
                else:
                    alle_geschafft = False
                    if st.button(f"🔥 Ich habe '{c['title']}' geschafft!", key=f"btn_done_{c['id']}", type="primary"):
                        logged_in_player["points"] = logged_in_player.get("points", 0) + int(c.get("points", 25))
                        if "completed_challenges" not in logged_in_player: logged_in_player["completed_challenges"] = []
                        logged_in_player["completed_challenges"].append(c_id_key)
                        speichere_daten(st.session_state.data)
                        st.balloons()
                        st.success(f"Punkte für '{c['title']}' gutgeschrieben!")
                        st.rerun()
            
            if alle_geschafft:
                st.info("🏆 Wahnsinn! Du hast bereits alle Aufgaben für diese Woche erledigt!")
                
        elif not logged_in_player and aktive_challenges:
            st.info("🔒 Logge dich in der Sidebar als Spieler ein, um die Challenges abzuhaken.")

    with c_sub2:
        st.markdown("### Taktik-Quiz & Punkte-Konto")
        master_katalog = st.session_state.data.get("quiz_pool", [])
        aktive_ids = st.session_state.data.get("active_quiz_ids", [])
        
        if is_trainer:
            st.markdown("#### Trainer-Verwaltung für Quiz & Fragenkatalog")
            tr_q_tab1, tr_q_tab2, tr_q_tab3, tr_q_tab4 = st.tabs([
                "🗓️ Wochen-Fragen aus Katalog wählen", 
                "🤖 Live Gemini-KI nach Fragen fragen",
                "✏️ Neue Frage manuell erstellen", 
                "🗂️ Gesamten Katalog verwalten"
            ])
            
            with tr_q_tab1:
                st.markdown("##### Aktive Wochen-Fragen auswählen")
                if not master_katalog:
                    st.warning("Dein Fragenkatalog ist noch leer.")
                else:
                    # Anzeige ohne Nummern; intern wird weiter über die ID gearbeitet
                    q_titel = {q["id"]: q["question"] for q in master_katalog}
                    gewaehlte_fragen_ids = st.multiselect(
                        "Aktive Fragen aus dem Katalog für diese Woche bestimmen:", 
                        options=list(q_titel.keys()),
                        default=[i for i in q_titel if i in aktive_ids],
                        format_func=lambda i: q_titel.get(i, str(i)),
                    )
                    
                    if st.button("💾 Wochen-Fragen aktivieren", type="primary"):
                        neue_aktive_ids = list(gewaehlte_fragen_ids)
                        st.session_state.data["active_quiz_ids"] = neue_aktive_ids
                        
                        for n_id in neue_aktive_ids:
                            q_obj = next((x for x in master_katalog if x["id"] == n_id), None)
                            if q_obj: q_obj["used_count"] = q_obj.get("used_count", 0) + 1
                            
                        if speichere_daten(st.session_state.data):
                            st.success(f"Erfolgreich {len(neue_aktive_ids)} Fragen für die Woche aktiviert!")
                        st.rerun()

            with tr_q_tab2:
                st.markdown("##### Echte Google Gemini-KI um Taktikfragen bitten")
                if gemini_key:
                    st.caption("🟢 Live Gemini KI aktiv & einsatzbereit")
                else:
                    st.warning("⚠️ Kein Gemini API Key hinterlegt.")
                    
                fokus_thema = st.selectbox("Taktischer Schwerpunkt:", [PRINZIPIEN_THEMA, "Umschaltspiel & Gegenpressing", "Spielaufbau & Raumaufteilung", "Defensivverhalten & Zweikampf", "Flügelspiel & Flanken", "Chancenauswertung"])
                st.caption("Die KI berücksichtigt automatisch eure Team-Prinzipien und passende Übungen aus der Sammlung.")
                
                if st.button("✨ Live Gemini-KI nach 2 neuen Taktikfragen fragen"):
                    gem_q_res = generiere_echte_ki_fragen(
                        fokus_thema, gemini_key,
                        prinzipien=st.session_state.data.get("principles", []),
                        uebungen=st.session_state.data.get("exercises", []))
                    if gem_q_res:
                        st.session_state.fresh_gemini_questions = gem_q_res
                        st.toast("Echte KI-Taktikfragen empfangen!")

                if "fresh_gemini_questions" in st.session_state and st.session_state.fresh_gemini_questions:
                    st.markdown("---")
                    st.markdown("**Die KI schlägt vor:**")
                    for idx, ki_q in enumerate(st.session_state.fresh_gemini_questions):
                        q_prinzip = str(ki_q.get('prinzip', '') or '').strip()
                        prinzip_zeile = f"\n\n• **Prinzip-Bezug:** {q_prinzip}" if q_prinzip and q_prinzip != "-" else ""
                        st.info(f"**Frage:** {ki_q['question']}\n\n• **Optionen:** {', '.join(ki_q['options'])}\n\n• **Lösung:** {ki_q['correct']}{prinzip_zeile}")
                        if st.button("➕ KI-Frage dauerhaft in den Katalog speichern", key=f"add_gem_q_{idx}"):
                            neue_id = max([q["id"] for q in master_katalog] + [0]) + 1
                            master_katalog.append({
                                "id": neue_id,
                                "question": ki_q["question"],
                                "options": ki_q["options"],
                                "correct": ki_q["correct"],
                                "points": ki_q.get("points", 10),
                                "used_count": 0
                            })
                            st.session_state.data["quiz_pool"] = master_katalog
                            if speichere_daten(st.session_state.data):
                                st.success("Frage in deinen Katalog gespeichert!")
                            st.rerun()

            with tr_q_tab3:
                st.markdown("##### Eigenen Frage-Entwurf zum Katalog hinzufügen")
                with st.form("neue_frage_form"):
                    m_q = st.text_input("Deine Taktikfrage:")
                    m_a = st.text_input("Antwort A:")
                    m_b = st.text_input("Antwort B:")
                    m_c = st.text_input("Antwort C:")
                    m_correct = st.selectbox("Richtige Option:", [m_a, m_b, m_c])
                    m_pts = st.number_input("Punkte für richtige Antwort:", min_value=5, max_value=50, value=10)
                    
                    if st.form_submit_button("💾 Im Katalog speichern", type="primary"):
                        if not m_q or not m_a or not m_b or not m_c:
                            st.error("Bitte alle Felder ausfüllen!")
                        else:
                            neue_id = max([q["id"] for q in master_katalog] + [0]) + 1
                            master_katalog.append({
                                "id": neue_id,
                                "question": m_q.strip(),
                                "options": [f"A) {m_a.strip()}", f"B) {m_b.strip()}", f"C) {m_c.strip()}"],
                                "correct": m_correct.strip() if m_correct.startswith("A)") or m_correct.startswith("B)") or m_correct.startswith("C)") else f"A) {m_correct.strip()}",
                                "points": int(m_pts),
                                "used_count": 0
                            })
                            st.session_state.data["quiz_pool"] = master_katalog
                            if speichere_daten(st.session_state.data):
                                st.success("Neue Frage im Katalog gespeichert!")
                            st.rerun()

            with tr_q_tab4:
                st.markdown("##### Alle Fragen im Gesamtkatalog:")
                if not master_katalog: 
                    st.write("Katalog ist leer.")
                else:
                    for q in master_katalog:
                        is_active_str = " (🟢 DIESE WOCHE AKTIV)" if q["id"] in aktive_ids else ""
                        
                        with st.expander(f"✏️ {q['question']} {is_active_str}"):
                            with st.form(f"edit_q_form_{q['id']}"):
                                eq_q = st.text_input("Taktikfrage:", value=q.get("question", ""))
                                
                                opts = q.get("options", ["A) ", "B) ", "C) "])
                                while len(opts) < 3: opts.append("")
                                
                                val_a = opts[0][3:].strip() if opts[0].startswith("A)") else opts[0]
                                val_b = opts[1][3:].strip() if opts[1].startswith("B)") else opts[1]
                                val_c = opts[2][3:].strip() if opts[2].startswith("C)") else opts[2]
                                
                                eq_a = st.text_input("Antwort A:", value=val_a)
                                eq_b = st.text_input("Antwort B:", value=val_b)
                                eq_c = st.text_input("Antwort C:", value=val_c)
                                
                                cur_corr = q.get("correct", "")
                                corr_idx = 0
                                if cur_corr.startswith("B)"): corr_idx = 1
                                elif cur_corr.startswith("C)"): corr_idx = 2
                                
                                eq_correct = st.selectbox("Richtige Option:", ["Option A", "Option B", "Option C"], index=corr_idx)
                                eq_pts = st.number_input("Punkte:", min_value=5, max_value=50, value=int(q.get("points", 10)))
                                
                                if st.form_submit_button("💾 Änderungen speichern", type="primary"):
                                    q["question"] = eq_q.strip()
                                    q["options"] = [f"A) {eq_a.strip()}", f"B) {eq_b.strip()}", f"C) {eq_c.strip()}"]
                                    
                                    if eq_correct == "Option A": q["correct"] = f"A) {eq_a.strip()}"
                                    elif eq_correct == "Option B": q["correct"] = f"B) {eq_b.strip()}"
                                    else: q["correct"] = f"C) {eq_c.strip()}"
                                    
                                    q["points"] = int(eq_pts)
                                    if speichere_daten(st.session_state.data):
                                        st.toast("🎉 Frage erfolgreich aktualisiert!", icon="✏️")
                                    st.rerun()
                                    
                            if bestaetige_loeschen(f"del_q_{q['id']}", "🗑️ Frage aus Katalog löschen"):
                                st.session_state.data["quiz_pool"] = [x for x in master_katalog if x["id"] != q["id"]]
                                st.session_state.data["active_quiz_ids"] = [x for x in aktive_ids if x != q["id"]]
                                if speichere_daten(st.session_state.data):
                                    st.success("Frage gelöscht!")
                                st.rerun()
            st.divider()

        aktive_fragen = [q for q in master_katalog if q["id"] in aktive_ids]
        if not aktive_fragen:
            st.info("Für diese Woche stehen noch keine aktiven Taktik-Fragen bereit. Schau bald wieder rein!")
        else:
            if logged_in_player:
                solved_ids = logged_in_player.get("solved_quizzes", [])
                unsolved_questions = [q for q in aktive_fragen if q["id"] not in solved_ids]
                
                if not unsolved_questions:
                    st.success("🏆 Du hast bereits ALLE aktiven Taktikfragen für diese Woche gelöst! Super gemacht!")
                else:
                    st.markdown(f"**Hi {logged_in_player['name']}, hier sind deine offenen Wochen-Fragen:**")
                    user_answers = {}
                    for q in unsolved_questions:
                        st.markdown(f"##### {q['question']} (`+{q.get('points', 10)} EP`)")
                        user_answers[q["id"]] = st.radio("Wähle deine Antwort:", q["options"], key=f"user_q_{q['id']}", index=None)
                        st.write("")
                    
                    if st.button("🎯 Antworten auswerten & EP kassieren", type="primary"):
                        neue_punkte = 0
                        neu_geloest = []
                        for q in unsolved_questions:
                            ans = user_answers.get(q["id"])
                            if ans and ans.strip().lower() == q["correct"].strip().lower():
                                neue_punkte += q.get("points", 10)
                                neu_geloest.append(q["id"])
                        
                        if neue_punkte > 0:
                            logged_in_player["points"] = logged_in_player.get("points", 0) + neue_punkte
                            if "solved_quizzes" not in logged_in_player: logged_in_player["solved_quizzes"] = []
                            logged_in_player["solved_quizzes"].extend(neu_geloest)
                            speichere_daten(st.session_state.data)
                            st.balloons()
                            st.success(f"🎉 Richtig gewusst! Du hast `{neue_punkte} EP` erhalten! Dein neues Level liegt bei `{berechne_level(gesamt_ep(logged_in_player))}`.")
                            st.rerun()
                        else:
                            st.error("❌ Das war leider noch nicht ganz richtig. Lies dir die Fragen nochmal genau durch!")
            else:
                st.info("🔒 Logge dich in der Sidebar als Spieler ein, um die Taktikfragen zu beantworten und Erfahrungspunkte zu sammeln.")

# --- TAB 3.6: GESCHÜTZTE VIDEOANALYSE ---
# --- VIDEO-ARCHIV: mehrere Videos pro Spieler (nur Links, keine Dateien) ---
def video_liste(spieler):
    """Alle Videos eines Spielers, neuestes zuerst. Ein altes Einzelvideo (video_url) zählt als erster Eintrag."""
    videos = list(spieler.get("videos") or [])
    if not videos and (spieler.get("video_url") or spieler.get("video_notes")):
        videos = [{"id": 1, "datum": "", "titel": "Videoanalyse", "url": spieler.get("video_url", ""), "notizen": spieler.get("video_notes", "")}]
    return sorted(videos, key=lambda v: (str(v.get("datum", "")), v.get("id", 0)), reverse=True)

def speichere_video_liste(spieler, videos):
    """Speichert das Archiv; video_url/video_notes zeigen weiter auf das neueste Video (Kompatibilität)."""
    videos = sorted(videos, key=lambda v: (str(v.get("datum", "")), v.get("id", 0)), reverse=True)
    spieler["videos"] = videos
    spieler["video_url"] = videos[0].get("url", "") if videos else ""
    spieler["video_notes"] = videos[0].get("notizen", "") if videos else ""

def zeige_video(url):
    if not url:
        st.caption("Kein Video-Link hinterlegt.")
        return
    try:
        st.video(url)
    except Exception:
        st.error("Das Video konnte nicht geladen werden. Bitte prüfe den Link.")

if selected_tab == "🎥 Videoanalyse":
    st.subheader("Videoanalyse & Coaching-Notizen")
    
    if is_trainer and not logged_in_player:
        st.markdown("#### Trainer-Panel: Video-Archiv der Spieler")
        if not nur_spieler:
            st.info("Keine Spieler im Kader hinterlegt.")
        else:
            sel_v_player = st.selectbox("Wähle den Spieler aus:", sorted([sp["name"] for sp in nur_spieler]))
            p_obj = next((x for x in nur_spieler if x["name"] == sel_v_player), None)
            videos = video_liste(p_obj)

            with st.form("neues_video_form", clear_on_submit=True):
                st.markdown("##### Neues Video hinzufügen")
                f1, f2 = st.columns([1, 2])
                v_datum = f1.date_input("Datum:", value=datetime.today())
                v_titel = f2.text_input("Titel:", placeholder="z. B. Spiel gegen VfL, 2. Halbzeit")
                v_url = st.text_input("Video-Link (YouTube, Vimeo oder MP4-Link):")
                v_notes = st.text_area("Deine Coaching-Notizen:", height=120)
                if st.form_submit_button("🎥 Video zum Archiv hinzufügen", type="primary"):
                    if not v_url.strip():
                        st.error("Bitte gib einen Video-Link ein.")
                    else:
                        neue_id = max([v.get("id", 0) for v in videos] + [0]) + 1
                        videos.append({"id": neue_id, "datum": str(v_datum), "titel": v_titel.strip() or "Videoanalyse",
                                       "url": v_url.strip(), "notizen": v_notes.strip()})
                        speichere_video_liste(p_obj, videos)
                        videos = video_liste(p_obj)
                        if speichere_daten(st.session_state.data):
                            st.success(f"Video für {sel_v_player} gespeichert!")

            st.markdown(f"##### Archiv von {sel_v_player} ({len(videos)} Videos)")
            if not videos:
                st.info("Noch keine Videos hinterlegt.")
            for v in videos:
                datum_txt = f"{v.get('datum')} · " if v.get("datum") else ""
                with st.expander(f"🎬 {datum_txt}{v.get('titel', 'Videoanalyse')}"):
                    zeige_video(v.get("url", ""))
                    if v.get("notizen"):
                        st.info(v["notizen"])
                    if bestaetige_loeschen(f"del_video_{p_obj['id']}_{v.get('id')}", "🗑️ Video aus dem Archiv löschen"):
                        rest = [x for x in videos if x.get("id") != v.get("id")]
                        speichere_video_liste(p_obj, rest)
                        if speichere_daten(st.session_state.data):
                            st.toast("🗑️ Video gelöscht!")
                        st.rerun()
                
    elif logged_in_player:
        st.markdown(f"#### Hi {logged_in_player['name']}, hier sind deine persönlichen Analysen:")
        
        # Älterer Weg: lokale MP4-Datei im Ordner "videos" (falls vorhanden)
        lokales_video = os.path.join("videos", f"{logged_in_player['name'].lower()}.mp4")
        if os.path.exists(lokales_video):
            st.video(lokales_video)

        meine_videos = video_liste(logged_in_player)
        if not meine_videos and not os.path.exists(lokales_video):
            st.info("Für dich wurde aktuell noch kein Video hinterlegt. Schau nach dem nächsten Spiel wieder rein!")
        for i, v in enumerate(meine_videos):
            datum_txt = f"{v.get('datum')} · " if v.get("datum") else ""
            with st.expander(f"🎬 {datum_txt}{v.get('titel', 'Videoanalyse')}", expanded=(i == 0)):
                c_v1, c_v2 = st.columns([2, 1])
                with c_v1:
                    zeige_video(v.get("url", ""))
                with c_v2:
                    st.markdown("##### Trainer-Notizen für dich:")
                    if v.get("notizen"):
                        st.info(v["notizen"])
                    else:
                        st.write("Keine Notizen eingetragen.")

# --- TAB 4: KADER (TRAINER ONLY) ---
if selected_tab == "🏃‍♂️ Kader" and is_trainer:
    st.subheader("Kader, Positionen & PINs")
    st.info("💡 Tipp: In der Spalte **PIN** kannst du jedem Spieler ein 4-stelliges Geheim-Passwort für sein Video- & Challenge-Login zuteilen. PINs werden verschlüsselt gespeichert und erscheinen danach nur noch als '🔒 gesetzt'. Zum Ändern einfach eine neue PIN eintippen.")

    def neue_pin_aus_tabelle(tabellen_wert, alte_pin):
        """Übernimmt die PIN aus der Kader-Tabelle: unverändert lassen, löschen oder neu verschlüsseln."""
        wert = "" if tabellen_wert is None else str(tabellen_wert).strip()
        if wert.lower() in ("nan", "none"):
            wert = ""
        if wert == PIN_ANZEIGE_GESETZT:
            return alte_pin
        if not wert:
            return ""
        return verschluessele_pin(wert)
    kader_liste = []
    # Trainer stehen nicht in der Kader-Tabelle, sondern weiter unten in einer eigenen Liste
    for p in [x for x in st.session_state.data["players"] if x.get("role", "Spieler") == "Spieler"]:
        pos = p.get("positions", [])
        kader_liste.append({
            "ID": str(p["id"]), "Nr.": int(p.get("number", "")) if str(p.get("number", "")).isdigit() else None, 
            "Name": p["name"], "Rolle": p.get("role", "Spieler"), "Starker Fuß": p.get("foot", "Rechts"),
            "Prio 1": pos[0] if len(pos) > 0 else "-", "Prio 2": pos[1] if len(pos) > 1 else "-", 
            "Prio 3": pos[2] if len(pos) > 2 else "-", "Prio 4": pos[3] if len(pos) > 3 else "-", 
            "Prio 5": pos[4] if len(pos) > 4 else "-",
            "PAC": int(p.get("base_pac", 75)), "SHO": int(p.get("base_sho", 60)), 
            "PAS": int(p.get("base_pas", 65)), "DRI": int(p.get("base_dri", 70)), 
            "DEF": int(p.get("base_def", 55)), "PHY": int(p.get("base_phy", 65)),
            "PIN": PIN_ANZEIGE_GESETZT if p.get("pin") else ""
        })
    kader_df = pd.DataFrame(kader_liste)
    # Sortierung wählbar machen (Klick auf die Spaltenköpfe geht nicht, weil man in der Tabelle Zeilen hinzufügen kann)
    sortier_spalten = [s for s in kader_df.columns if s not in ("ID", "PIN")] if not kader_df.empty else ["Nr."]
    sort_c1, sort_c2 = st.columns([3, 1])
    sortier_spalte = sort_c1.selectbox("Sortieren nach", sortier_spalten, format_func=lambda s: SKILL_ANZEIGE.get(s, s), index=sortier_spalten.index("Nr.") if "Nr." in sortier_spalten else 0, key="kader_sortier_spalte")
    sortier_absteigend = sort_c2.toggle("Absteigend", value=False, key="kader_sortier_absteigend")
    if not kader_df.empty:
        kader_df = kader_df.sort_values(
            by=sortier_spalte, ascending=not sortier_absteigend, na_position="last",
            key=(lambda spalte: spalte.str.lower()) if kader_df[sortier_spalte].dtype == object else None
        ).reset_index(drop=True)
    st.caption("Hinweis: Erst sortieren, dann bearbeiten. Ein Wechsel der Sortierung verwirft noch nicht gespeicherte Änderungen.")

    editiertes_kader = st.data_editor(kader_df, hide_index=True, column_config={
        "ID": None, "Rolle": st.column_config.SelectboxColumn(options=["Spieler", "Trainer"], required=True), 
        "Nr.": st.column_config.NumberColumn("Nr.", format="%d"), 
        "Starker Fuß": st.column_config.SelectboxColumn(options=["Links", "Rechts"]),
        "Prio 1": st.column_config.SelectboxColumn(options=["-"] + POSITIONS), 
        "Prio 2": st.column_config.SelectboxColumn(options=["-"] + POSITIONS),
        "Prio 3": st.column_config.SelectboxColumn(options=["-"] + POSITIONS),
        "Prio 4": st.column_config.SelectboxColumn(options=["-"] + POSITIONS),
        "Prio 5": st.column_config.SelectboxColumn(options=["-"] + POSITIONS),
        **{k: st.column_config.NumberColumn(SKILL_ANZEIGE[k]) for k in SKILL_SCHLUESSEL},
        "PIN": st.column_config.TextColumn("PIN (Login)", max_chars=10, help="Neue PIN eintippen, um sie zu ändern. '🔒 gesetzt' heißt: PIN ist hinterlegt (verschlüsselt). Feld leeren = PIN löschen.")
    }, num_rows="dynamic", use_container_width=True)
    
    st.caption("Wer in der Spalte **Rolle** auf „Trainer“ gesetzt wird, verschwindet nach dem Speichern aus dem Kader und aus allen Statistiken.")

    trainer_liste = [{"ID": str(p["id"]), "Name": p["name"], "Rolle": "Trainer"}
                     for p in st.session_state.data["players"] if p.get("role", "Spieler") != "Spieler"]
    with st.expander(f"🧑‍🏫 Trainer ({len(trainer_liste)}): nicht im Kader, in keiner Statistik und beim SpielerPlus-Import ignoriert"):
        if trainer_liste:
            st.caption("Um jemanden wieder als Spieler zu führen: Rolle auf „Spieler“ stellen und unten speichern.")
            editierte_trainer = st.data_editor(pd.DataFrame(trainer_liste), hide_index=True, disabled=["ID"], column_config={
                "ID": None, "Rolle": st.column_config.SelectboxColumn(options=["Spieler", "Trainer"], required=True)
            }, use_container_width=True, key="kader_trainer_editor")
        else:
            editierte_trainer = pd.DataFrame(columns=["ID", "Name", "Rolle"])
            st.caption("Noch keine Trainer hinterlegt.")

    if st.button("💾 Alle Änderungen im Kader speichern", type="primary"):
        neuer_kader = []
        # Trainer aus der eigenen Liste übernehmen (Name und Rolle können dort geändert werden)
        for _, t_row in editierte_trainer.iterrows():
            t_orig = next((p for p in st.session_state.data["players"] if str(p["id"]) == str(t_row["ID"])), None)
            if not t_orig:
                continue
            if str(t_row["Name"]).strip():
                t_orig["name"] = str(t_row["Name"]).strip()
            t_orig["role"] = str(t_row["Rolle"])
            if t_orig["role"] == "Spieler":
                # Zurück zum Spieler: fehlende Startwerte ergänzen, damit die Karte funktioniert
                if not t_orig.get("positions"): t_orig["positions"] = ["ZM"]
                for feld, standard in (("base_pac", 75), ("base_sho", 60), ("base_pas", 65), ("base_dri", 70), ("base_def", 55), ("base_phy", 65)):
                    t_orig.setdefault(feld, standard)
            neuer_kader.append(t_orig)
        for index, row in editiertes_kader.iterrows():
            row_id, pos_liste = row.get("ID"), []
            for col in ["Prio 1", "Prio 2", "Prio 3", "Prio 4", "Prio 5"]:
                if row.get(col, "-") != "-": pos_liste.append(row.get(col))
            nr_str = str(int(float(row.get("Nr.")))) if pd.notna(row.get("Nr.")) else ""
            orig = next((p for p in st.session_state.data["players"] if str(p["id"]) == str(row_id)), None) if pd.notna(row_id) else None
            
            if orig:
                orig["name"], orig["role"], orig["number"], orig["positions"] = str(row["Name"]), str(row["Rolle"]), nr_str, (pos_liste if row["Rolle"] == "Spieler" else [])
                orig["foot"] = str(row.get("Starker Fuß", "Rechts"))
                orig["pin"] = neue_pin_aus_tabelle(row["PIN"], orig.get("pin", ""))
                if row["Rolle"] == "Spieler":
                    orig["base_pac"], orig["base_sho"], orig["base_pas"] = int(row["PAC"]), int(row["SHO"]), int(row["PAS"])
                    orig["base_dri"], orig["base_def"], orig["base_phy"] = int(row["DRI"]), int(row["DEF"]), int(row["PHY"])
                neuer_kader.append(orig)
            elif str(row["Name"]).strip():
                neuer_kader.append({
                    "id": max([p["id"] for p in neuer_kader] + [p["id"] for p in st.session_state.data["players"]] + [0]) + 1, 
                    "name": str(row["Name"]), "role": str(row["Rolle"]), "foot": str(row.get("Starker Fuß", "Rechts")), "number": nr_str, "positions": pos_liste, "training": [], "matches": [],
                    "pin": neue_pin_aus_tabelle(row["PIN"], ""), "video_url": "", "video_notes": "", "points": 0, "completed_challenges": [], "solved_quizzes": [],
                    "base_pac": int(row["PAC"] or 75), "base_sho": int(row["SHO"] or 60), "base_pas": int(row["PAS"] or 65),
                    "base_dri": int(row["DRI"] or 70), "base_def": int(row["DEF"] or 55), "base_phy": int(row["PHY"] or 65)
                })
        st.session_state.data["players"] = neuer_kader
        if speichere_daten(st.session_state.data):
            st.success("Kader erfolgreich aktualisiert!")

# --- TAB 5: TRAINING & SPIEL LOGGEN ---
if (selected_tab in ["⚽ Spiel loggen", "📝 Loggen (Training & Spiel)"]) and is_trainer:
    st.subheader("Training & Spieltag loggen")
    
    tab_tr_log, tab_match_log = st.tabs(["🏃‍♂️ Training loggen", "⚽ Spieltag loggen"])
    
    with tab_tr_log:
        st.markdown("#### Trainingseinheit protokollieren")
        
        # 1. Alle Datums-Einträge sammeln, die aus SpielerPlus-Imports stammen (Event-Type: "training")
        alle_tr_daten = set()
        for p in nur_spieler:
            for t in p.get("training", []):
                t_type = str(t.get("type", "")).strip().lower()
                if t_type == "training" and t.get("date"):
                    alle_tr_daten.add(t.get("date"))
                    
        sortierte_tr_daten = sorted(list(alle_tr_daten), reverse=True)
        
        c_mode, c_sel = st.columns([1, 2])
        log_modus = c_mode.radio("Modus:", ["📅 Aus SpielerPlus-Import wählen", "➕ Manuelles Datum"], horizontal=True, key="tr_log_mode")
        
        selected_tr_date_str = ""
        
        if log_modus == "📅 Aus SpielerPlus-Import wählen":
            if sortierte_tr_daten:
                selected_tr_date_str = c_sel.selectbox("Wähle ein Training aus deinem SpielerPlus-Import:", sortierte_tr_daten, key="tr_log_sp_select")
            else:
                c_sel.info("Noch keine Trainings aus SpielerPlus importiert. Importiere zuerst eine Datei in Tab '📥 Import' oder nutze den manuellen Modus.")
        else:
            manual_date = c_sel.date_input("Datum der Einheit:", datetime.today(), key="tr_log_manual_date")
            selected_tr_date_str = str(manual_date)
            
        if selected_tr_date_str:
            # Notiz/Kommentar aus einem bestehenden Eintrag herauskratzen
            bisherige_notiz = ""
            for p in nur_spieler:
                eintrag = next((t for t in p.get("training", []) if t.get("date") == selected_tr_date_str and str(t.get("type", "")).strip().lower() == "training"), None)
                if eintrag and eintrag.get("note"):
                    bisherige_notiz = eintrag.get("note")
                    break
                    
            tr_kommentar = st.text_area("📝 Trainings-Notizen / Durchgeführte Übungen:", value=bisherige_notiz, placeholder="z. B. Schwerpunkt Gegenpressing. Passübung im Viertelfeld lief super, im Rondo noch zu viele Ballverluste.", key="tr_log_kommentar")
            
            st.divider()
            st.markdown(f"#### Anwesenheit am {selected_tr_date_str} & 📸 Siegerfoto-Check")
            
            tr_spieler_daten = []
            
            if log_modus == "📅 Aus SpielerPlus-Import wählen":
                st.caption("Die Anwesenheit kommt aus deinem SpielerPlus-Import und lässt sich hier korrigieren: Häkchen bei „Anwesend“ setzen oder entfernen und speichern.")
                for p in nur_spieler:
                    tr_history = p.get("training", [])
                    sp_eintrag = next((t for t in tr_history if t.get("date") == selected_tr_date_str and str(t.get("type", "")).strip().lower() == "training"), None)
                    
                    war_anwesend = sp_eintrag["present"] if sp_eintrag else False
                    status_txt = "✅ Anwesend" if war_anwesend else ("❌ Abwesend" if sp_eintrag else "❓ Keine Daten")

                    tr_spieler_daten.append({
                        "ID": str(p["id"]),
                        "Name": p["name"],
                        "Anwesenheit Status": status_txt,
                        "Anwesend ⚽": bool(war_anwesend),
                        "🏆 Siegerfoto-Team": bool(sp_eintrag and sp_eintrag.get("siegerfoto"))
                    })
                    
                df_tr_log = pd.DataFrame(tr_spieler_daten)
                if not df_tr_log.empty:
                    df_tr_log = df_tr_log.sort_values(by="Name").reset_index(drop=True)
                    
                editiertes_tr_log = st.data_editor(
                    df_tr_log,
                    hide_index=True,
                    disabled=["ID", "Name", "Anwesenheit Status"],
                    column_config={
                        "ID": None,
                        "Name": st.column_config.TextColumn("Spielername"),
                        "Anwesenheit Status": st.column_config.TextColumn("Bisher gespeichert"),
                        "Anwesend ⚽": st.column_config.CheckboxColumn("Anwesend ⚽"),
                        "🏆 Siegerfoto-Team": st.column_config.CheckboxColumn("🏆 Siegerfoto?")
                    },
                    use_container_width=True
                )
            else:
                st.caption("Manuelles Training: Hak an, wer beim Training anwesend war und wer das Abschlussspiel gewonnen hat!")
                for p in nur_spieler:
                    # Prüfen, ob für das manuelle Datum bereits Daten existieren
                    tr_history = p.get("training", [])
                    ex_eintrag = next((t for t in tr_history if t.get("date") == selected_tr_date_str and str(t.get("type", "")).strip().lower() == "training"), None)
                    is_anw_init = ex_eintrag["present"] if ex_eintrag else True

                    tr_spieler_daten.append({
                        "ID": str(p["id"]),
                        "Name": p["name"],
                        "Anwesend ⚽": is_anw_init,
                        "🏆 Siegerfoto-Team": bool(ex_eintrag and ex_eintrag.get("siegerfoto"))
                    })
                    
                df_tr_log = pd.DataFrame(tr_spieler_daten)
                if not df_tr_log.empty:
                    df_tr_log = df_tr_log.sort_values(by="Name").reset_index(drop=True)
                    
                editiertes_tr_log = st.data_editor(
                    df_tr_log,
                    hide_index=True,
                    disabled=["ID", "Name"],
                    column_config={
                        "ID": None,
                        "Name": st.column_config.TextColumn("Spielername"),
                        "Anwesend ⚽": st.column_config.CheckboxColumn("Anwesend ⚽"),
                        "🏆 Siegerfoto-Team": st.column_config.CheckboxColumn("🏆 Siegerfoto?")
                    },
                    use_container_width=True
                )
            
            st.caption(f"📸 Siegerfotos werden pro Training gespeichert. Ein neues Häkchen zählt +1 Foto und +{SIEGERFOTO_EP} EP, ein entferntes Häkchen zieht beides wieder ab. "
                       "Erneutes Speichern zählt nichts doppelt.")
            nur_vermerken = st.checkbox(
                "Siegerfotos nur vermerken, nicht zählen (für Fotos, die schon vor dieser Änderung gezählt wurden)",
                key="tr_log_nur_vermerken",
                help="Für Trainings, deren Siegerfotos du schon früher eingetragen hast: Die Häkchen werden am Training gespeichert, Foto-Zähler und EP bleiben unverändert.")
            if st.button("💾 Trainingseinheit speichern", type="primary", key="save_tr_log_btn"):
                anwesenheit_geaendert = 0
                siegerfotos_geaendert = 0
                for index, row in editiertes_tr_log.iterrows():
                    sp = next((x for x in st.session_state.data["players"] if str(x["id"]) == str(row["ID"])), None)
                    if sp:
                        if "training" not in sp:
                            sp["training"] = []
                        
                        is_winner = bool(row["🏆 Siegerfoto-Team"])
                        
                        if log_modus == "📅 Aus SpielerPlus-Import wählen":
                            # Anwesenheit aus dem Import übernehmen, Korrekturen aus der Tabelle speichern
                            is_anw = bool(row["Anwesend ⚽"])
                            bestehender_eintrag = next((t for t in sp["training"] if t.get("date") == selected_tr_date_str and str(t.get("type", "")).strip().lower() == "training"), None)
                            if bestehender_eintrag:
                                if bool(bestehender_eintrag.get("present")) != is_anw:
                                    anwesenheit_geaendert += 1
                                bestehender_eintrag["present"] = is_anw
                                bestehender_eintrag["note"] = tr_kommentar.strip()
                            elif is_anw:
                                # Spieler ohne Import-Eintrag nur anlegen, wenn er als anwesend markiert wurde
                                # (sonst würde ein neuer Abwesenheits-Eintrag seine Beteiligung verschlechtern)
                                sp["training"].append({"date": selected_tr_date_str, "type": "training", "present": True, "note": tr_kommentar.strip()})
                                anwesenheit_geaendert += 1
                        else:
                            # Manuelles Training: Anwesenheit direkt speichern
                            is_anw = bool(row["Anwesend ⚽"])
                            bestehender_eintrag = next((t for t in sp["training"] if t.get("date") == selected_tr_date_str and str(t.get("type", "")).strip().lower() == "training"), None)
                            if bestehender_eintrag:
                                if bool(bestehender_eintrag.get("present")) != is_anw:
                                    anwesenheit_geaendert += 1
                                bestehender_eintrag["present"] = is_anw
                                bestehender_eintrag["note"] = tr_kommentar.strip()
                            else:
                                sp["training"].append({"date": selected_tr_date_str, "type": "training", "present": is_anw, "note": tr_kommentar.strip()})
                            
                        # Siegerfoto am Training vermerken; gezählt wird nur, wenn sich das Häkchen geändert hat
                        tr_eintrag = next((t for t in sp["training"] if t.get("date") == selected_tr_date_str and str(t.get("type", "")).strip().lower() == "training"), None)
                        if is_winner and tr_eintrag is None:
                            # Wer auf dem Siegerfoto ist, war beim Training
                            tr_eintrag = {"date": selected_tr_date_str, "type": "training", "present": True, "note": tr_kommentar.strip()}
                            sp["training"].append(tr_eintrag)
                        war_winner = bool(tr_eintrag and tr_eintrag.get("siegerfoto"))
                        if tr_eintrag is not None and is_winner != war_winner:
                            if is_winner:
                                tr_eintrag["siegerfoto"] = True
                            else:
                                tr_eintrag.pop("siegerfoto", None)
                            if not nur_vermerken:
                                schritt = 1 if is_winner else -1
                                sp["winner_pics_count"] = max(sp.get("winner_pics_count", 0) + schritt, 0)
                                sp["points"] = max(sp.get("points", 0) + SIEGERFOTO_EP * schritt, 0)  # ±SIEGERFOTO_EP für das Siegerfoto
                                siegerfotos_geaendert += 1
                            
                berechne_statistiken.clear()
                if speichere_daten(st.session_state.data):
                    st.balloons()
                    st.toast(f"🎉 Training vom {selected_tr_date_str} gespeichert" + (f" · Anwesenheit bei {anwesenheit_geaendert} Spieler(n) geändert" if anwesenheit_geaendert else "")
                             + (f" · Siegerfotos bei {siegerfotos_geaendert} Spieler(n) angepasst" if siegerfotos_geaendert else ""))
                st.rerun()

    with tab_match_log:
        st.markdown("#### Spieltag Statistiken loggen")
        c_meta1, c_meta2, c_meta3 = st.columns(3); m_datum = c_meta1.date_input("Datum Spiel", datetime.today()); m_type = c_meta2.selectbox("Spielart", ["Ligaspiel", "Testspiel"]); m_opponent = c_meta3.text_input("Gegner", placeholder="z.B. VfL Hamburg")
        col_blau, col_gelb = st.columns(2)
        with col_blau: st.markdown("<b>🔵 Team Blau Ergebnisse</b>", unsafe_allow_html=True); sub_b = st.columns(4); m_b1 = sub_b[0].text_input("Sp. 1", "0:0", key="b1"); m_b2 = sub_b[1].text_input("Sp. 2", "0:0", key="b2"); m_b3 = sub_b[2].text_input("Sp. 3", "0:0", key="b3"); m_b4 = sub_b[3].text_input("Sp. 4", "0:0", key="b4")
        with col_gelb: st.markdown("<b>🟡 Team Gelb Ergebnisse</b>", unsafe_allow_html=True); sub_g = st.columns(4); m_g1 = sub_g[0].text_input("Sp. 1", "0:0", key="g1"); m_g2 = sub_g[1].text_input("Sp. 2", "0:0", key="g2"); m_g3 = sub_g[2].text_input("Sp. 3", "0:0", key="g3"); m_g4 = sub_g[3].text_input("Sp. 4", "0:0", key="g4")
        st.divider(); spiel_liste = []
        for p in nur_spieler:
            planung = st.session_state.zuweisungen.get(str(p["id"]), "🤖 KI entscheidet")
            default_status = "❌ Nicht in Kader" if planung == "❌ Abwesend" else ("🔵 Team Blau" if planung == "🤖 KI entscheidet" else planung)
            spiel_liste.append({"ID": str(p["id"]), "Name": p["name"], "Team / Status": default_status, "⚽ Tore": 0, "Vorlagen": 0})
        spiel_df = pd.DataFrame(spiel_liste)
        if not spiel_df.empty: spiel_df = spiel_df.sort_values(by="Name").reset_index(drop=True)
        editiertes_spiel = st.data_editor(spiel_df, disabled=["ID", "Name"], hide_index=True, column_config={"ID": None, "Team / Status": st.column_config.SelectboxColumn(options=["🔵 Team Blau", "🟡 Team Gelb", "🔄 Ersatzbank", "❌ Nicht im Kader"], required=True), "⚽ Tore": st.column_config.NumberColumn(min_value=0, format="%d"), "Vorlagen": st.column_config.NumberColumn(min_value=0, format="%d")}, use_container_width=True)
        if st.button("Spieltag speichern", type="primary"):
            if not m_opponent.strip(): st.error("Gegner fehlt!")
            else:
                r_blau = [m_b1.strip() or "-", m_b2.strip() or "-", m_b3.strip() or "-", m_b4.strip() or "-"]
                r_gelb = [m_g1.strip() or "-", m_g2.strip() or "-", m_g3.strip() or "-", m_g4.strip() or "-"]
                for index, row in editiertes_spiel.iterrows():
                    spieler = next(p for p in st.session_state.data["players"] if str(p["id"]) == str(row["ID"]))
                    if "matches" not in spieler: spieler["matches"] = []
                    status = row["Team / Status"]
                    db_team = "Blau" if status == "🔵 Team Blau" else ("Gelb" if status == "🟡 Team Gelb" else ("Ersatz" if status == "🔄 Ersatzbank" else "Abwesend"))
                    act = db_team in ["Blau", "Gelb", "Ersatz"]
                    spieler["matches"].append({"date": str(m_datum), "opponent": m_opponent.strip(), "type": m_type, "team_blau_results": r_blau, "team_gelb_results": r_gelb, "played": act, "team": db_team, "goals": int(row["⚽ Tore"]) if act else 0, "assists": int(row["Vorlagen"]) if act else 0})
                if speichere_daten(st.session_state.data):
                    st.success("Spieltag erfolgreich archiviert!")

# --- TAB 6: KI TWIN-TEAMS + VOLLSTÄNDIGE ALGORITHMIK ---
if selected_tab == "🤖 KI Twin-Teams" and is_trainer:
    st.subheader("KI Twin-Aufstellung")
    
    st.markdown("#### Formations-Vorlagen")
    presets = st.session_state.data.get("formation_presets", {})
    preset_namen = ["-- Eigene Formation wählen --"] + list(presets.keys())
    
    col_preset_sel, col_preset_save = st.columns([2, 1])
    
    selected_preset = col_preset_sel.selectbox("Vorlage laden:", preset_namen, key="preset_selector")
    
    # Ausgewählte Vorlage in die Multiselects laden
    if selected_preset != "-- Eigene Formation wählen --" and st.session_state.get("last_loaded_preset") != selected_preset:
        p_data = presets[selected_preset]
        st.session_state["def_b"] = p_data.get("def_b", [])
        st.session_state["mid_b"] = p_data.get("mid_b", [])
        st.session_state["att_b"] = p_data.get("att_b", [])
        st.session_state["def_g"] = p_data.get("def_g", [])
        st.session_state["mid_g"] = p_data.get("mid_g", [])
        st.session_state["att_g"] = p_data.get("att_g", [])
        st.session_state["last_loaded_preset"] = selected_preset
        st.rerun()

    with col_preset_save.popover("💾 Vorlage speichern"):
        neuer_preset_name = st.text_input("Name der Vorlage:", placeholder="z.B. 7+1 Offensiv")
        if st.button("Speichern", type="primary", use_container_width=True):
            if neuer_preset_name.strip():
                if "formation_presets" not in st.session_state.data:
                    st.session_state.data["formation_presets"] = {}
                st.session_state.data["formation_presets"][neuer_preset_name.strip()] = {
                    "def_b": st.session_state.get("def_b", []),
                    "mid_b": st.session_state.get("mid_b", []),
                    "att_b": st.session_state.get("att_b", []),
                    "def_g": st.session_state.get("def_g", []),
                    "mid_g": st.session_state.get("mid_g", []),
                    "att_g": st.session_state.get("att_g", [])
                }
                if speichere_daten(st.session_state.data):
                    st.success(f"Vorlage '{neuer_preset_name}' gespeichert!")
                st.rerun()
            else:
                st.error("Bitte einen Namen eingeben.")

    st.markdown("#### Formations-Baukasten (Unabhängig pro Team)")
    st.caption("Stelle für Team Blau und Gelb individuelle Formationen und Spieleranzahlen ein. Der TW ist immer gesetzt.")
    
    c_form_b, c_form_g = st.columns(2)
    
    with c_form_b:
        st.markdown("##### 🔵 Team Blau")
        def_b = st.multiselect("🛡️ Abwehr (Blau)", options=["LV", "LIV", "IV", "RIV", "RV"], default=["LIV", "RIV"], key="def_b")
        mid_b = st.multiselect("🧭 Mittelfeld (Blau)", options=["LM", "LZDM", "ZDM", "RZDM", "LZM", "ZM", "RZM", "LZOM", "ZOM", "RZOM", "RM"], default=["LZM", "RZM"], key="mid_b")
        att_b = st.multiselect("🎯 Sturm (Blau)", options=["LF", "LS", "MS", "RS", "RF"], default=["MS"], key="att_b")
        st.info(f"Feldspieler Blau: {len(def_b)+len(mid_b)+len(att_b)}")
        
    with c_form_g:
        st.markdown("##### 🟡 Team Gelb")
        def_g = st.multiselect("🛡️ Abwehr (Gelb)", options=["LV", "LIV", "IV", "RIV", "RV"], default=["LIV", "RIV"], key="def_g")
        mid_g = st.multiselect("🧭 Mittelfeld (Gelb)", options=["LM", "LZDM", "ZDM", "RZDM", "LZM", "ZM", "RZM", "LZOM", "ZOM", "RZOM", "RM"], default=["LZM", "RZM"], key="mid_g")
        att_g = st.multiselect("🎯 Sturm (Gelb)", options=["LF", "LS", "MS", "RS", "RF"], default=["MS"], key="att_g")
        st.info(f"Feldspieler Gelb: {len(def_g)+len(mid_g)+len(att_g)}")
        
    # Koordinaten- und Prio-Konfiguration für unser HTML-Taktikboard
    POS_CONFIG = {
        "TW":   {"x": 50, "y": 85, "prios": ["TW"]},
        "LV":   {"x": 15, "y": 65, "prios": ["LV", "LM", "LIV", "IV"]},
        "LIV":  {"x": 30, "y": 65, "prios": ["LIV", "IV", "LV", "LZDM"]},
        "IV":   {"x": 50, "y": 65, "prios": ["IV", "LIV", "RIV", "ZDM"]},
        "RIV":  {"x": 70, "y": 65, "prios": ["RIV", "IV", "RV", "RZDM"]},
        "RV":   {"x": 85, "y": 65, "prios": ["RV", "RM", "RIV", "IV"]},
        "LM":   {"x": 15, "y": 40, "prios": ["LM", "LF", "LV", "LZM"]},
        "LZDM": {"x": 35, "y": 52, "prios": ["LZDM", "ZDM", "LZM", "LIV"]},
        "ZDM":  {"x": 50, "y": 52, "prios": ["ZDM", "LZDM", "RZDM", "ZM"]},
        "RZDM": {"x": 65, "y": 52, "prios": ["RZDM", "ZDM", "RZM", "RIV"]},
        "LZM":  {"x": 35, "y": 40, "prios": ["LZM", "ZM", "LZDM", "LZOM"]},
        "ZM":   {"x": 50, "y": 40, "prios": ["ZM", "LZM", "RZM", "ZDM", "ZOM"]},
        "RZM":  {"x": 65, "y": 40, "prios": ["RZM", "ZM", "RZDM", "RZOM"]},
        "LZOM": {"x": 35, "y": 28, "prios": ["LZOM", "ZOM", "LZM", "LS"]},
        "ZOM":  {"x": 50, "y": 28, "prios": ["ZOM", "LZOM", "RZOM", "ZM", "MS"]},
        "RZOM": {"x": 65, "y": 28, "prios": ["RZOM", "ZOM", "RZM", "RS"]},
        "RM":   {"x": 85, "y": 40, "prios": ["RM", "RF", "RV", "RZM"]},
        "LF":   {"x": 15, "y": 15, "prios": ["LF", "LM", "LS", "MS"]},
        "LS":   {"x": 35, "y": 15, "prios": ["LS", "MS", "LF", "LZOM"]},
        "MS":   {"x": 50, "y": 15, "prios": ["MS", "LS", "RS", "ZOM"]},
        "RS":   {"x": 65, "y": 15, "prios": ["RS", "MS", "RF", "RZOM"]},
        "RF":   {"x": 85, "y": 15, "prios": ["RF", "RM", "RS", "MS"]}
    }

    gewaehltes_layout_blau = [{"id": "TW", "name": "TW", "x": 50, "y": 85, "prios": ["TW"]}]
    for p in def_b + mid_b + att_b:
        if p in POS_CONFIG: gewaehltes_layout_blau.append({"id": p, "name": p, "x": POS_CONFIG[p]["x"], "y": POS_CONFIG[p]["y"], "prios": POS_CONFIG[p]["prios"]})

    gewaehltes_layout_gelb = [{"id": "TW", "name": "TW", "x": 50, "y": 85, "prios": ["TW"]}]
    for p in def_g + mid_g + att_g:
        if p in POS_CONFIG: gewaehltes_layout_gelb.append({"id": p, "name": p, "x": POS_CONFIG[p]["x"], "y": POS_CONFIG[p]["y"], "prios": POS_CONFIG[p]["prios"]})

    st.markdown("#### Kader-Zuweisung")
    zuweisungs_liste = []
    for p in nur_spieler:
        zuweisungs_liste.append({"ID": str(p["id"]), "Nr.": int(p["number"]) if str(p["number"]).isdigit() else None, "Name": p["name"], "Hauptposition": p["positions"][0] if p["positions"] else "-", "Zuweisung / Status": st.session_state.zuweisungen.get(str(p["id"]), "🤖 KI entscheidet")})
    df_zuweisung = pd.DataFrame(zuweisungs_liste)
    if not df_zuweisung.empty: df_zuweisung = df_zuweisung.sort_values(by="Nr.", na_position="last").reset_index(drop=True)
    editiertes_kader_zuweisung = st.data_editor(df_zuweisung, hide_index=True, disabled=["ID", "Nr.", "Name", "Hauptposition"], column_config={"ID": None, "Nr.": st.column_config.NumberColumn("Nr.", format="%d"), "Zuweisung / Status": st.column_config.SelectboxColumn(options=["🤖 KI entscheidet", "🔵 Team Blau", "🟡 Team Gelb", "🔵 Ersatz Blau", "🟡 Ersatz Gelb", "❌ Abwesend"], required=True)}, use_container_width=True)

    btn_col1, btn_col2 = st.columns(2)
    berechnen_klick = btn_col1.button("🤖 KI Aufstellung berechnen", type="primary", use_container_width=True)
    alternative_klick = btn_col2.button("🔄 Alternative Variante berechnen", type="secondary", use_container_width=True)

    if berechnen_klick or alternative_klick:
        blau_fest, gelb_fest, ersatz_blau_fest, ersatz_gelb_fest, ki_pool = [], [], [], [], []
        for index, row in editiertes_kader_zuweisung.iterrows():
            p_id, status = int(row["ID"]), row["Zuweisung / Status"]
            st.session_state.zuweisungen[str(p_id)] = status
            if status == "❌ Abwesend": continue
            p_data = next((p for p in nur_spieler if p["id"] == p_id), None)
            if p_data:
                stats = berechne_statistiken(p_data); c_info = {"id": p_id, "name": p_data["name"], "nr": p_data.get("number", ""), "foot": p_data.get("foot", "Rechts"), "positions": p_data.get("positions", ["ZM"]), "beteiligung": stats["Beteiligung"]}
                if status == "🔵 Team Blau": blau_fest.append(c_info)
                elif status == "🟡 Team Gelb": gelb_fest.append(c_info)
                elif status == "🔵 Ersatz Blau": ersatz_blau_fest.append(c_info)
                elif status == "🟡 Ersatz Gelb": ersatz_gelb_fest.append(c_info)
                elif status == "🤖 KI entscheidet": ki_pool.append(c_info)

        if alternative_klick: random.shuffle(blau_fest); random.shuffle(gelb_fest); random.shuffle(ki_pool); st.toast("Alternative geladen!")
        else: blau_fest.sort(key=lambda x: x["beteiligung"], reverse=True); gelb_fest.sort(key=lambda x: x["beteiligung"], reverse=True); ki_pool.sort(key=lambda x: x["beteiligung"], reverse=True)

        def waehle_spieler_taktik_mix(praeferenzen, team_id, rollen_id, is_alt):
            hoechster_score, bester = -1, None
            # Ersatzspieler werden NIEMALS in die Startelf der anderen Mannschaft gesteckt!
            pool = (blau_fest + ki_pool) if team_id == "Blau" else (gelb_fest + ki_pool)
            for c in pool:
                if c["name"] in genutzte_namen: continue
                max_b = 0
                for pr in praeferenzen:
                    if pr in c["positions"]: b = 100 - (c["positions"].index(pr) * 20); max_b = max(max_b, b)
                    else:
                        for al in c["positions"]:
                            if sind_verwandt(pr, al): b = 100 - (c["positions"].index(al) * 20) - 25; max_b = max(max_b, b)
                score = (c["beteiligung"] * 0.55) + (max_b * 0.45)
                if c in (blau_fest if team_id == "Blau" else gelb_fest): score += 1000
                if is_alt: score += random.uniform(-3, 3)
                if score > hoechster_score: hoechster_score = score; bester = c
            if bester:
                genutzte_namen.add(bester["name"])
                nr_b = f'<span class="nr">#{esc(bester["nr"])}</span>' if bester["nr"] else ''
                alle_kader_namen = [sp["name"] for sp in nur_spieler]
                fuss_k = "(L)" if bester.get("foot") == "Links" else "(R)"
                anzeige_name = esc(f"{kurzes_namensformat(bester['name'], alle_kader_namen)} {fuss_k}")
                return f'<div class="player" id="{team_id}_{rollen_id}" draggable="true" ondragstart="drag(event)">{nr_b}<span class="name-text">{anzeige_name}</span></div>'
            return ""

        t_blau, t_gelb, genutzte_namen = {}, {}, set(); is_alt = bool(alternative_klick)
        
        # KI füllt Team Blau
        for slot in gewaehltes_layout_blau:
            r_id = slot["id"]
            t_blau[r_id] = waehle_spieler_taktik_mix(slot["prios"], "Blau", r_id, is_alt)
            
        # KI füllt Team Gelb
        for slot in gewaehltes_layout_gelb:
            r_id = slot["id"]
            t_gelb[r_id] = waehle_spieler_taktik_mix(slot["prios"], "Gelb", r_id, is_alt)

        # Smarte positionsbasierte Verteilung der verbleibenden KI-Spieler auf die Ersatzbänke
        übrige_ki = [c for c in ki_pool if c["name"] not in genutzte_namen]
        bench_blau = [c for c in ersatz_blau_fest if c["name"] not in genutzte_namen]
        bench_gelb = [c for c in ersatz_gelb_fest if c["name"] not in genutzte_namen]
        
        for c in übrige_ki:
            p_haupt = c["positions"][0] if c["positions"] else "ZM"
            
            # Zähle, wie viele Spieler mit ähnlicher Position bereits auf der jeweiligen Bank sitzen
            blau_matching = sum(1 for b in bench_blau if b["positions"] and (b["positions"][0] == p_haupt or sind_verwandt(b["positions"][0], p_haupt)))
            gelb_matching = sum(1 for g in bench_gelb if g["positions"] and (g["positions"][0] == p_haupt or sind_verwandt(g["positions"][0], p_haupt)))
            
            # Weise den Spieler der Bank zu, die auf dieser Position noch dünner besetzt ist
            if blau_matching < gelb_matching:
                bench_blau.append(c)
            elif gelb_matching < blau_matching:
                bench_gelb.append(c)
            else:
                # Bei Gleichstand bekommt die insgesamt kürzere Bank den Zuschlag
                if len(bench_blau) <= len(bench_gelb):
                    bench_blau.append(c)
                else:
                    bench_gelb.append(c)

        alle_kader_namen = [sp["name"] for sp in nur_spieler]
        def name_mit_fuss(x):
            return esc(f"{kurzes_namensformat(x['name'], alle_kader_namen)} {'(L)' if x.get('foot') == 'Links' else '(R)'}")
            
        def nr_span(x):
            return f'<span class="nr">#{esc(x["nr"])}</span>' if x["nr"] else ""
            
        b_blau_list = [f'<div class="player" id="bBlau_{i}" draggable="true" ondragstart="drag(event)">{nr_span(x)}<span class="name-text">{name_mit_fuss(x)}</span></div>' for i, x in enumerate(bench_blau)]
        b_gelb_list = [f'<div class="player" id="bGelb_{i}" draggable="true" ondragstart="drag(event)">{nr_span(x)}<span class="name-text">{name_mit_fuss(x)}</span></div>' for i, x in enumerate(bench_gelb)]
        
        st.session_state.duo_pitch_html = generiere_duo_pitch_html(
            t_blau, "".join(b_blau_list), gewaehltes_layout_blau,
            t_gelb, "".join(b_gelb_list), gewaehltes_layout_gelb
        )

    if "duo_pitch_html" in st.session_state:
        st.info("💡 **Taktikboard aktiv:** Du kannst Spieler-Karten jetzt frei zwischen Startelf, Ersatzbänken und allen Teams hin- und herschieben!")
        zeige_html(st.session_state.duo_pitch_html, height=850)
    else: 
        st.warning("Aufstellung muss berechnet werden.")

# --- TAB 7: SPIELERPLUS IMPORT (TRAINER ONLY) ---
if selected_tab == "📥 Import (SpielerPlus)" and is_trainer:
    st.subheader("Import aus SpielerPlus")
    hochgeladene_datei = st.file_uploader("Datei auswählen", type=["csv", "xlsx"])
    if hochgeladene_datei is not None:
        try:
            df_import = pd.read_csv(hochgeladene_datei, sep=";") if hochgeladene_datei.name.endswith('.csv') else pd.read_excel(hochgeladene_datei)
            st.dataframe(df_import.head(2))
            spalten = df_import.columns.tolist()
            
            def f_sp(w):
                for i, s in enumerate(spalten):
                    if s.lower() in w: return i
                for i, s in enumerate(spalten):
                    if any(x in s.lower() for x in w) and "team" not in s.lower(): return i
                return 0
                
            c1, c2, c3, c4 = st.columns(4)
            name_sp = c1.selectbox("Name Spalte", spalten, index=f_sp(["user_name", "spielername", "spieler", "name"]))
            tail_sp = c2.selectbox("Beteiligung Spalte", spalten, index=f_sp(["user_participation", "zusage", "status"]))
            dat_sp = c3.selectbox("Datum Spalte", spalten, index=f_sp(["event_date_start", "datum", "date"]))
            typ_sp = c4.selectbox("Event-Typ Spalte", spalten, index=f_sp(["event_type", "typ", "art"]))
            
            st.divider()
            st.markdown("#### Namens-Zuordnung überprüfen")
            st.caption("Prüfe, ob die Namen aus der CSV-Datei korrekt mit deinen Spielern verknüpft sind.")
            
            # Alle einzigartigen Namen aus der CSV holen
            csv_namen = df_import[name_sp].astype(str).str.strip().unique().tolist()
            TRAINER_OPTION = "🧑‍🏫 Trainer (nicht importieren)"
            db_spieler_namen = sorted([p["name"] for p in st.session_state.data["players"] if p.get("role", "Spieler") == "Spieler"])
            db_trainer_namen = {p["name"].lower() for p in st.session_state.data["players"] if p.get("role", "Spieler") != "Spieler"}
            
            mapping_daten = []
            for csv_name in csv_namen:
                # Versuch einer automatischen Zuordnung (Case-Insensitive); bekannte Trainer werden automatisch herausgefiltert
                if csv_name.lower() in db_trainer_namen:
                    match = TRAINER_OPTION
                else:
                    match = next((db_n for db_n in db_spieler_namen if db_n.lower() == csv_name.lower()), "➕ Als neuen Spieler anlegen")
                mapping_daten.append({"Name in CSV": csv_name, "Zuordnung in App": match})
            st.caption("Trainer bitte auf „🧑‍🏫 Trainer (nicht importieren)“ stellen. Die App merkt sich das und filtert sie beim nächsten Import automatisch heraus.")
            
            mapping_df = pd.DataFrame(mapping_daten)
            
            # Editor für die Zuordnung
            editiertes_mapping = st.data_editor(
                mapping_df,
                hide_index=True,
                disabled=["Name in CSV"],
                column_config={
                    "Zuordnung in App": st.column_config.SelectboxColumn(
                        "Verknüpfen mit...",
                        options=["➕ Als neuen Spieler anlegen", TRAINER_OPTION, "❌ Ignorieren (Nicht importieren)"] + db_spieler_namen,
                        required=True
                    )
                },
                use_container_width=True
            )
            
            # Erzeuge ein Dictionary für schnellen Lookup beim Import
            mapping_dict = {row["Name in CSV"]: row["Zuordnung in App"] for _, row in editiertes_mapping.iterrows()}

            if st.button("💾 Daten jetzt verarbeiten", type="primary"):
                imp = 0
                # Als Trainer markierte Namen merken (Rolle „Trainer“), damit sie künftig automatisch herausgefiltert werden
                for csv_name, ziel in mapping_dict.items():
                    if ziel != TRAINER_OPTION:
                        continue
                    vorhanden = next((x for x in st.session_state.data["players"] if x["name"].lower() == csv_name.lower()), None)
                    if vorhanden:
                        vorhanden["role"] = "Trainer"
                        vorhanden["positions"] = []
                    else:
                        st.session_state.data["players"].append({"id": max([x["id"] for x in st.session_state.data["players"]]+[0])+1, "name": csv_name, "role": "Trainer", "number": "", "positions": [], "training": [], "matches": [], "pin": "", "video_url": "", "video_notes": "", "points": 0, "completed_challenges": [], "solved_quizzes": []})
                for index, row in df_import.iterrows():
                    p_n_csv = str(row[name_sp]).strip()
                    ziel_name = mapping_dict.get(p_n_csv, "❌ Ignorieren (Nicht importieren)")
                    
                    if ziel_name in ("❌ Ignorieren (Nicht importieren)", TRAINER_OPTION):
                        continue
                        
                    p_t = str(row[tail_sp]).strip().lower()
                    p_d = str(row[dat_sp]).strip().split(" ")[0]
                    p_y = str(row[typ_sp]).strip()
                    
                    erfolgs_woerter = ["status_confirmed", "ja", "zugesagt", "anwesend", "erschienen", "teilgenommen", "1", "true", "yes"]
                    anw = any(wort in p_t for wort in erfolgs_woerter)
                    
                    # Spieler finden oder neu anlegen
                    if ziel_name == "➕ Als neuen Spieler anlegen":
                        sp = next((x for x in st.session_state.data["players"] if p_n_csv.lower() == x["name"].lower()), None)
                        if not sp: 
                            sp = {"id": max([x["id"] for x in st.session_state.data["players"]]+[0])+1, "name": p_n_csv, "role": "Spieler", "number": "", "positions": ["ZM"], "training": [], "matches": [], "pin": "", "video_url": "", "video_notes": "", "points": 0, "completed_challenges": [], "solved_quizzes": []}
                            st.session_state.data["players"].append(sp)
                    else:
                        sp = next(x for x in st.session_state.data["players"] if x["name"] == ziel_name)
                        
                    # Training eintragen
                    if "training" not in sp: sp["training"] = []
                    bestehender_eintrag = next((t for t in sp["training"] if t.get('date') == p_d and t.get('type') == p_y), None)
                    if bestehender_eintrag: 
                        bestehender_eintrag["present"] = anw
                    else: 
                        sp["training"].append({"date": p_d, "type": p_y, "present": anw})
                    imp += 1
                    
                if speichere_daten(st.session_state.data):
                    st.toast("🎉 Daten erfolgreich aktualisiert!", icon="🚀")
                st.success(f"🎉 Erfolg! {imp} Einträge wurden verarbeitet.")
        except Exception as e: st.error(f"Fehler: {e}")

    st.write(""); st.divider(); st.markdown("### ⚠️ Gefahrenzone")

    # Einmalige Umrechnung alter Siegerfotos von 15 auf 5 EP (von Pascal am 30.12.2026 freigegeben).
    # Der Eintrag "migrationen" in den Daten merkt sich, dass sie schon gelaufen ist, damit nichts doppelt abgezogen wird.
    erledigte_migrationen = st.session_state.data.get("migrationen", [])
    if "siegerfoto_5ep" not in erledigte_migrationen:
        abzug_liste = [(p, int(p.get("winner_pics_count", 0) or 0) * 10) for p in nur_spieler if int(p.get("winner_pics_count", 0) or 0) > 0]
        with st.expander("📸 Alte Siegerfotos einmalig auf 5 EP umrechnen"):
            st.caption("Früher gab es 15 EP pro Siegerfoto, jetzt 5. Hier werden jedem Spieler pro bisherigem Foto einmalig 10 EP abgezogen (nie unter 0). "
                       "Das geht nur ein einziges Mal. Lade vorher am besten unter „📜 Team-DNA“ ein Backup herunter.")
            if abzug_liste:
                st.dataframe(pd.DataFrame([{"Spieler": p["name"], "Siegerfotos": int(p.get("winner_pics_count", 0) or 0),
                                            "EP vorher": gesamt_ep(p), "Abzug": abzug, "EP nachher": gesamt_ep(p) - min(abzug, int(p.get("points", 0) or 0))}
                                           for p, abzug in abzug_liste]), hide_index=True, use_container_width=True)
            else:
                st.info("Kein Spieler hat bisher Siegerfotos, es gibt nichts abzuziehen.")
            foto_ok = st.checkbox("Ich will die Siegerfoto-EP jetzt einmalig umrechnen", key="confirm_siegerfoto_umrechnung")
            if st.button("📸 Jetzt umrechnen", type="primary", disabled=not foto_ok):
                for p, abzug in abzug_liste:
                    p["points"] = max(int(p.get("points", 0) or 0) - abzug, 0)
                st.session_state.data["migrationen"] = erledigte_migrationen + ["siegerfoto_5ep"]
                if speichere_daten(st.session_state.data):
                    st.toast(f"Erledigt: Bei {len(abzug_liste)} Spielern wurden die Siegerfoto-EP umgerechnet.", icon="📸")
                st.rerun()
    alle_trainings_ok = st.checkbox("Ich bin sicher, dass ALLE Trainingsdaten gelöscht werden sollen", key="confirm_del_all_training")
    if st.button("💥 Alle Trainingsdaten unwiderruflich löschen", type="secondary", disabled=not alle_trainings_ok):
        for p in st.session_state.data["players"]: p["training"] = []
        if speichere_daten(st.session_state.data):
            st.toast("🔥 Gelöscht!", icon="🗑️")
        st.success("Trainingszähler steht wieder auf 0%!")

# # --- TAB 8: MAẞGESCHNEIDERTER KI 5-PHASEN TRAININGSPLANER ---
if selected_tab == "📋 Trainingsplaner" and is_trainer:
    st.subheader("5-Phasen-Trainingsplaner")
    st.caption("Massgeschneidert auf deinen Platz: Feld, Material und Dauer stellst du unter ⚙️ Rahmenbedingungen ein.")


    p_tab_gen, p_tab_db, p_tab_draw, p_tab_pdf = st.tabs([
        "✨ KI-Einheit generieren",
        "🗂️ Übungssammlung",
        "🎨 Skizzen zeichnen",
        "🧱 Einheiten-Baukasten & PDF-Export",
        ])
    
    with p_tab_draw:
        st.markdown("### Taktik-Skizzen für deine Übungen zeichnen")
        st.caption("Nutze das Board, um eigene Skizzen zu erstellen. Klicke im Board auf '⚽ An Übung senden', kopiere den Code und verknüpfe ihn direkt mit einer Übung.")
        
        render_html5_taktikboard()
        
        st.divider()
        st.markdown("#### Skizze aus Board einer Übung zuweisen")
        
        db_exercises = st.session_state.data.get("exercises", [])
        
        with st.form("assign_sketch_form"):
            code_input = st.text_area("📋 Taktik-Code hier einfügen (aus '⚽ An Übung senden'):", height=70)
            
            ex_options = {"➕ Als NEUE Übung anlegen": -1}
            for ex in db_exercises:
                ex_options[f"[{ex.get('phase', 'Phase')}] {ex.get('name', 'Übung')}"] = ex["id"]
                
            selected_ex_label = st.selectbox("Ziel-Übung auswählen:", list(ex_options.keys()))
            selected_ex_id = ex_options[selected_ex_label]
            
            # Zusatzfelder, falls die Skizze als neue Übung angelegt werden soll
            new_ex_name = st.text_input("Name der neuen Übung (nur wichtig bei 'Als NEUE Übung anlegen'):")
            new_ex_phase = st.selectbox("Phase (nur bei neuer Übung):", PHASEN_NAMEN)
            
            if st.form_submit_button("💾 Skizze jetzt verknüpfen & speichern", type="primary"):
                if not code_input.strip():
                    st.error("Bitte füge zuerst den Taktik-Code aus dem Board ein!")
                elif selected_ex_id == -1 and not new_ex_name.strip():
                    st.error("Bitte gib einen Namen für die neue Übung ein!")
                else:
                    if selected_ex_id == -1:
                        # Neue Übung in der DB anlegen
                        neue_id = max([x.get("id", 0) for x in db_exercises] + [0]) + 1
                        neue_uebung = {
                            "id": neue_id,
                            "name": new_ex_name.strip(),
                            "phase": new_ex_phase,
                            "schwerpunkt": "Eigene Skizze",
                            "spieler": "Kader",
                            "tw": "Egal",
                            "aufbau": "Manuell erstellt mit Skizze aus Taktikboard.",
                            "grafik": code_input.strip()
                        }
                        st.session_state.data["exercises"].append(neue_uebung)
                        st.toast(f"🎉 Neue Übung '{new_ex_name}' mit Skizze gespeichert!", icon="⚽")
                    else:
                        # Bestehende Übung in der DB aktualisieren
                        target_ex = next((x for x in db_exercises if x["id"] == selected_ex_id), None)
                        if target_ex:
                            target_ex["grafik"] = code_input.strip()
                            st.toast(f"🎉 Skizze erfolgreich an '{target_ex['name']}' angehängt!", icon="🔗")
                            
                    speichere_daten(st.session_state.data)
                    st.rerun()

    with p_tab_pdf:
        st.markdown("### Stelle deine heutige Einheit zusammen")
        st.caption("Wähle aus deiner Datenbank für jede der 5 Phasen die passende Übung aus.")

        db_exercises = st.session_state.data.get("exercises", [])

        if not db_exercises:
            st.warning("Deine Datenbank ist noch leer. Speichere zuerst Übungen aus dem KI-Planer oder lege welche an!")
        else:
            col_meta1, col_meta2 = st.columns([2, 1])
            with col_meta1:
                plan_titel = st.text_input("Titel der Einheit:", value="U13 Viertelfeld-Einheit")
            with col_meta2:
                plan_datum = st.date_input("Datum des Trainings:")

            st.divider()
            st.markdown("##### Übungssammlung für heutigen Kader filtern:")
            b_f1, b_f2 = st.columns([1.5, 1])
            with b_f1:
                b_sp_bereich = st.slider("Spieleranzahl-Bereich:", min_value=4, max_value=max(30, len(nur_spieler)), value=(6, 20), key="baukasten_sp_slider")
                b_min_sp, b_max_sp = b_sp_bereich
            with b_f2:
                b_filter_tw = st.selectbox("Verfügbare Torhüter (TW):", ["Egal", "Ohne TW (0)", "1 TW", "2 TW"], key="baukasten_tw_select")

            st.divider()
            gewaehlte_einheit = []

            # Für jede der 5 Phasen ein gefiltertes Auswahlfeld erzeugen
            for i, phase_name in enumerate(PHASEN_NAMEN, 1):
                st.markdown(f"#### {phase_name}")
                
                target_phase = phase_name.lower()
                passende = []
                
                for ex in db_exercises:
                    ex_phase = str(ex.get("phase", ex.get("phase_title", ""))).strip().lower()
                    
                    if not ex_phase or ex_phase == "phase":
                        continue
                    
                    if ex_phase in target_phase or target_phase in ex_phase:
                        # 1. Spieleranzahl-Bereich prüfen
                        sp_str = str(ex.get("spieler", ""))
                        nums = [int(n) for n in re.findall(r'\d+', sp_str)]
                        if nums:
                            ex_min, ex_max = min(nums), max(nums)
                            if ex_max < b_min_sp or ex_min > b_max_sp:
                                continue

                        # 2. Torhüter (TW) Filter prüfen
                        tw_val = str(ex.get("tw", "")).strip()
                        full_text = f"{ex.get('name', '')} {ex.get('aufbau', '')} {ex.get('schwerpunkt', '')} {sp_str}".lower()
                        
                        if b_filter_tw == "Ohne TW (0)":
                            if "0 tw" in tw_val or "ohne" in tw_val.lower():
                                pass
                            elif "2 tw" in full_text or "1 tw" in full_text or "torwart" in full_text or "torhüter" in full_text:
                                if "ohne tw" not in full_text and "kein tw" not in full_text:
                                    continue
                        elif b_filter_tw == "1 TW":
                            if "1 tw" in tw_val:
                                pass
                            elif "2 tw" in full_text or "2 torhüter" in full_text or "ohne tw" in full_text:
                                if "1 tw" not in full_text and "1 torwart" not in full_text and "1 torhüter" not in full_text:
                                    continue
                        elif b_filter_tw == "2 TW":
                            if "2 tw" in tw_val:
                                pass
                            elif "2 tw" not in full_text and "2 torhüter" in full_text and "2 torwarte" not in full_text and "zwei tw" not in full_text:
                                continue

                        passende.append(ex)

                if passende:
                    options_map = {
                        f"{ex.get('name', 'Ohne Name')} ({ex.get('spieler', 'Kader')})": ex 
                        for ex in passende
                    }
                    
                    selected_keys = st.multiselect(
                        f"Übung(en) für {phase_name} wählen:", 
                        options=list(options_map.keys()), 
                        key=f"baukasten_p_{i}"
                    )
                    
                    for k in selected_keys:
                        gewaehlte_einheit.append(options_map[k])
                else:
                    st.warning(f"⚠️ Keine passende Übung für '{phase_name}' mit diesen Kriterien ({b_min_sp}–{b_max_sp} Spieler, {b_filter_tw}) in der Datenbank.")

            st.divider()

            # Download-Button erscheint, sobald mindestens 1 Übung gewählt wurde
            if len(gewaehlte_einheit) > 0:
                pdf_html = generiere_druck_html(plan_titel, plan_datum.strftime("%d.%m.%Y"), gewaehlte_einheit)
                
                st.download_button(
                    label="📄 Druckfertigen Trainingsplan herunterladen (HTML/PDF)",
                    data=pdf_html,
                    file_name=f"Trainingsplan_{plan_datum.strftime('%Y-%m-%d')}.html",
                    mime="text/html",
                    type="primary"
                )
                
                st.info("💡 **Tipp:** Wenn du die heruntergeladene Datei öffnest, klickst du einfach auf 'Als PDF speichern'. So erhältst du ein perfektes DIN A4 Dokument inkl. aller Taktikskizzen!")
            elif db_exercises:
                st.caption("ℹ️ Wähle mindestens eine Übung aus, um den PDF-Download freizuschalten.")
    with p_tab_gen:
        c_conf1, c_col2 = st.columns([1, 1])
        with c_conf1:
            anzahl_sp = st.number_input("Anzahl anwesender Spieler:", min_value=4, max_value=max(30, len(nur_spieler)), value=max(len(nur_spieler), 4) if nur_spieler else 14)
        with c_col2:
            anzahl_tw = st.selectbox("Verfügbare Torhüter (TW):", ["Egal", "Ohne TW (0)", "1 TW", "2 TW"], index=0, key="gen_tw_select")

        st.markdown("##### Welche Phasen sollen neu generiert werden?")
        ch_col1, ch_col2, ch_col3, ch_col4, ch_col5 = st.columns(5)
        p1_active = ch_col1.checkbox("Phase 1\n(Aufwärmen)", value=True)
        p2_active = ch_col2.checkbox("Phase 2\n(Passspiel)", value=True)
        p3_active = ch_col3.checkbox("Phase 3\n(Rondo)", value=True)
        p4_active = ch_col4.checkbox("Phase 4\n(Duelle)", value=True)
        p5_active = ch_col5.checkbox("Phase 5\n(Abschluss)", value=True)

        gewaehlte_phasen = [p1_active, p2_active, p3_active, p4_active, p5_active]

        # Optionaler Schwerpunkt: leer lassen = freies, abwechslungsreiches Training
        ki_schwerpunkt = st.text_input(
            "🎯 Schwerpunkt heute (optional):",
            placeholder="z. B. Spieleröffnung, Pressing, Torabschluss – leer lassen für freies Training",
            key="ki_schwerpunkt",
        )

        with st.expander("⚙️ Rahmenbedingungen (Dauer, Feld, Material)", expanded=False):
            r_col1, r_col2 = st.columns(2)
            ki_dauer_gesamt = r_col1.number_input("Gesamtdauer (Minuten):", min_value=30, max_value=150, value=90, step=5, key="ki_dauer")
            ki_feld = r_col2.selectbox("Feldgröße:", [STANDARD_FELD, "Halbes Feld (ca. 50x65 m)", "Kleinfeld (ca. 25x35 m)", "Ganzes Feld (ca. 65x100 m)"], key="ki_feld")
            ki_material = st.text_input("Verfügbares Material:", value=STANDARD_MATERIAL, key="ki_material")
            ki_phasen_dauer = berechne_phasen_dauer(int(ki_dauer_gesamt))
            st.caption("⏱️ Zeitaufteilung: " + " · ".join(f"P{i + 1}: {d} Min." for i, d in enumerate(ki_phasen_dauer)))
            ki_verlauf = lade_ki_verlauf()
            if ki_verlauf:
                st.caption(f"🧠 Die KI kennt die letzten {len(ki_verlauf)} erzeugten Einheiten und vermeidet Wiederholungen.")

        if st.button("✨ Neue KI-Einheit generieren", type="primary"):
            if not gemini_key:
                st.error("⚠️ Kein Gemini API Key hinterlegt.")
            else:
                with st.spinner("🤖 Gemini berechnet deine gewählten Phasen..."):
                    db_ex = st.session_state.data.get("exercises", [])
                    alter_plan = st.session_state.get("aktueller_ki_plan", None)
                    
                    neue_einheit = generiere_ki_einheit_5_phasen(
                        anzahl_sp, gewaehlte_phasen, gemini_key, db_ex, alter_plan, anzahl_tw,
                        schwerpunkt=ki_schwerpunkt, feld=ki_feld, material=ki_material,
                        phasen_dauer=ki_phasen_dauer, verlauf=lade_ki_verlauf(),
                    )
                    
                    if neue_einheit:
                        st.session_state.aktueller_ki_plan = neue_einheit
                        merke_ki_plan(neue_einheit, ki_schwerpunkt.strip())
                        st.toast("🎉 Übungen wurden aktualisiert!", icon="⚽")

        # ANZEIGE DES KI-GENERIEREN PLANS
        if "aktueller_ki_plan" in st.session_state and st.session_state.aktueller_ki_plan:
            st.divider()
            st.markdown(f"### Dein aktueller Trainingsplan ({anzahl_sp} Spieler)")
            
            for idx, ph in enumerate(st.session_state.aktueller_ki_plan):
                with st.container(border=True):
                    col_t, col_svg = st.columns([2, 1])
                    with col_t:
                        st.markdown(f"#### Phase {ph.get('phase_num', idx+1)}: {ph.get('exercise_name', 'Übung')}")
                        st.caption(f"📌 **Kategorie:** {ph.get('phase_title', PHASEN_NAMEN[idx])}")
                        st.caption(f"👥 **Geeignet für:** {ph.get('spieler_bereich', f'{anzahl_sp} Spieler')}" + (f"  ·  ⏱️ **Dauer:** {ph.get('dauer_min')} Min." if ph.get('dauer_min') else ""))
                        st.markdown(f"**🛠️ Aufbau & Material:**\n{ph.get('setup_text', '-')}")
                        st.markdown(f"**🏃‍♂️ Ablauf & Regeln:**\n{ph.get('flow_text', '-')}")
                        st.markdown(f"**🗣️ Coaching-Tipps:** {ph.get('coaching_points', '-')}")
                        
                        st.write("")
                        # SPEICHERKNOPF MIT DYNAMISCHEM SPIELER-BEREICH
                        if st.button(f"💾 In Übungs-Datenbank speichern", key=f"save_ex_{idx}_{ph.get('exercise_name')}"):
                            neue_id = max([x.get("id", 0) for x in st.session_state.data["exercises"]] + [0]) + 1
                            full_aufbau = f"🛠️ AUFBAU:\n{ph.get('setup_text', '')}\n\n🏃‍♂️ ABLAUF:\n{ph.get('flow_text', '')}"
                            
                            p_num = ph.get('phase_num', idx+1)
                            p_title_str = PHASEN_NAMEN[p_num - 1] if 1 <= p_num <= 5 else PHASEN_NAMEN[idx]

                            st.session_state.data["exercises"].append({
                                "id": neue_id,
                                "name": ph.get('exercise_name', 'KI Übung'),
                                "phase": p_title_str,
                                "schwerpunkt": "Viertelfeld / KI-Generiert",
                                "spieler": ph.get('spieler_bereich', f"{anzahl_sp} Spieler"),
                                "aufbau": full_aufbau,
                                "coaching": str(ph.get('coaching_points', '')).strip(),
                                "grafik": ph.get("svg_code", "")
                            })
                            if speichere_daten(st.session_state.data):
                                st.toast(f"🎉 '{ph.get('exercise_name')}' ({ph.get('spieler_bereich', '')}) gespeichert!", icon="💾")

                    with col_svg:
                        svg = ph.get('svg_code', '').strip()
                        if svg and '<svg' in svg:
                            # Skizze ist da -> Anzeigen
                            render_svg_responsive(svg, height=320)
                        else:
                            # Noch keine Skizze da -> Button anzeigen
                            st.info("Keine Skizze vorhanden.")
                            if st.button(f"🎨 Skizze mit KI generieren", key=f"draw_svg_{idx}"):
                                with st.spinner("🤖 Zeichne Taktik-Skizze..."):
                                    uebungs_infos = f"{ph.get('exercise_name')} | Aufbau: {ph.get('setup_text')} | Ablauf: {ph.get('flow_text')}"
                                    neue_skizze = generiere_ki_skizze(uebungs_infos, gemini_key)
                                    if neue_skizze:
                                        st.session_state.aktueller_ki_plan[idx]["svg_code"] = neue_skizze
                                        st.rerun()

            # CHAT-EINGABE FÜR ANPASSUNGEN
            st.divider()
            st.markdown("### Passt was nicht? Diskutiere mit Gemini:")
            user_chat_msg = st.chat_input("Änderungswunsch eingeben (z. B. 'Mach Phase 3 zu einem 4v2 Rondo')...")
            if user_chat_msg:
                with st.spinner("🤖 Gemini passt deinen Trainingsplan an..."):
                    angepasst = anpassung_ki_einheit_chat(st.session_state.aktueller_ki_plan, user_chat_msg, gemini_key, ki_feld, ki_material)
                    if angepasst:
                        st.session_state.aktueller_ki_plan = angepasst
                        st.success("Plan erfolgreich überarbeitet!")
                        st.rerun()

    # 2. ÜBUNGSSAMMLUNG (ANZEIGE & DETAIL-BEARBEITUNG)
    with p_tab_db:
        st.markdown("#### Gespeicherte Übungssammlung")
        
        db_exercises_offline = st.session_state.data.get("exercises", [])
        if db_exercises_offline:
            # Übungen nach Phase sortieren, damit der Offline-Katalog übersichtlich bleibt
            sortierte_uebungen = sorted(db_exercises_offline, key=lambda x: x.get("phase", ""))
            offline_html = generiere_druck_html("Gesamter Übungskatalog (Offline)", datetime.now().strftime("%d.%m.%Y"), sortierte_uebungen)
            
            st.download_button(
                label="📥 Gesamten Katalog für Offline-Nutzung herunterladen (HTML)",
                data=offline_html,
                file_name=f"Alsterbrueder_Offline_Katalog_{datetime.now().strftime('%Y-%m-%d')}.html",
                mime="text/html"
            )
            st.caption("💡 Lade diese Datei auf dein Handy herunter. Du kannst sie dort jederzeit im Browser öffnen – komplett ohne Internet!")
            st.write("")
        
        render_pdf_import_bereich(gemini_key)

        with st.expander("➕ Eigene Übung manuell anlegen (Offline-Modus)", expanded=False):
            with st.form("neue_uebung_form"):
                u_name = st.text_input("Name der Übung:")
                c_u1, c_u2 = st.columns([1, 1])
                with c_u1:
                    u_phase = st.selectbox("Trainings-Phase:", PHASEN_NAMEN)
                    u_players = st.text_input("Spieleranzahl (z. B. '10-14 Spieler'):")
                with c_u2:
                    u_focus = st.text_input("Schwerpunkt / Tag (z. B. 'Gegenpressing'):")
                    u_tw = st.selectbox("Verfügbare Torhüter (TW):", ["Egal", "Ohne TW (0)", "1 TW", "2 TW"])
                    
                u_setup = st.text_area("Ablauf und Variationen:", height=120)
                u_coaching = st.text_area("Coaching-Punkte:", height=90)
                u_gfx = st.text_area("Taktik-Code / SVG Skizze (Optional, aus Taktikboard kopierbar):", height=80)
                
                if st.form_submit_button("💾 Übung lokal speichern", type="primary"):
                    if not u_name.strip():
                        st.error("Bitte gib der Übung einen Namen!")
                    else:
                        neue_id = max([x.get("id", 0) for x in st.session_state.data["exercises"]] + [0]) + 1
                        neue_uebung = {
                            "id": neue_id, 
                            "name": u_name.strip(), 
                            "phase": u_phase, 
                            "schwerpunkt": u_focus.strip(), 
                            "spieler": u_players.strip(), 
                            "tw": u_tw,
                            "aufbau": u_setup.strip(), 
                            "coaching": u_coaching.strip(),
                            "grafik": u_gfx.strip()
                        }
                        st.session_state.data["exercises"].append(neue_uebung)
                        if speichere_daten(st.session_state.data):
                            st.toast("🎉 Übung erfolgreich offline gespeichert!", icon="💾")
                        st.rerun()

        st.divider()
        if not st.session_state.data["exercises"]:
            st.info("Deine Übungssammlung ist aktuell noch leer. Speichere Übungen aus dem KI-Planer oder lege manuell welche an.")
        else:
           # --- DYNAMISCHER 3-FACH FILTER (PHASE, SPIELER-BEREICH & TORHÜTER) ---
            f_col1, f_col2, f_col3 = st.columns([1.2, 1.8, 1])
            
            with f_col1:
                filter_phase = st.selectbox("Nach Phase filtern:", ["Alle 5 Phasen"] + PHASEN_NAMEN)
                
            with f_col2:
                filter_sp_bereich = st.slider("Spieleranzahl-Bereich:", min_value=4, max_value=max(30, len(nur_spieler)), value=(6, 20))
                min_sp, max_sp = filter_sp_bereich

            with f_col3:
                filter_tw = st.selectbox("Verfügbare Torhüter (TW):", ["Egal", "Ohne TW (0)", "1 TW", "2 TW"], key="db_tw_select")

            for ex in st.session_state.data["exercises"]:
                # 1. Phasen-Filter
                if filter_phase != "Alle 5 Phasen" and ex.get("phase") != filter_phase:
                    continue

                # 2. Dynamischer Spieleranzahl-Bereich Filter (prüft Überschneidungen)
                sp_str = str(ex.get("spieler", ""))
                nums = [int(n) for n in re.findall(r'\d+', sp_str)]
                if nums:
                    ex_min, ex_max = min(nums), max(nums)
                    if ex_max < min_sp or ex_min > max_sp:
                        continue

                # 3. Torhüter (TW) Filter (mit smarter Text-Erkennung)
                tw_val = str(ex.get("tw", "")).strip()
                full_text = f"{ex.get('name', '')} {ex.get('aufbau', '')} {ex.get('schwerpunkt', '')} {sp_str}".lower()
                
                if filter_tw == "Ohne TW (0)":
                    if "0 tw" in tw_val or "ohne" in tw_val.lower():
                        pass
                    elif "2 tw" in full_text or "1 tw" in full_text or "torwart" in full_text or "torhüter" in full_text:
                        if "ohne tw" not in full_text and "kein tw" not in full_text:
                            continue
                elif filter_tw == "1 TW":
                    if "1 tw" in tw_val:
                        pass
                    elif "2 tw" in full_text or "2 torhüter" in full_text or "ohne tw" in full_text:
                        if "1 tw" not in full_text and "1 torwart" not in full_text and "1 torhüter" not in full_text:
                            continue
                elif filter_tw == "2 TW":
                    if "2 tw" in tw_val:
                        pass
                    elif "2 tw" not in full_text and "2 torhüter" in full_text and "2 torwarte" not in full_text and "zwei tw" not in full_text:
                        continue
                    
                # 3. NACHTRÄGLICHES BEARBEITEN & GRAFIK-VORSCHAU
                with st.expander(f"✏️ [{ex.get('phase', 'Phase')}] {ex.get('name', 'Übung')}", expanded=False):
                    
                    # --- RESPONSIVE SKIZZEN-VORSCHAU IN DER DATENBANK ---
                    svg_code = ex.get('grafik', '').strip()
                    if svg_code and '<svg' in svg_code:
                      st.markdown('**🎨 Taktik-Skizze mit Maßangaben:**')
                      render_svg_responsive(svg_code, height=340)
                    elif svg_code and svg_code.startswith('['):
                      st.markdown('**🎨 Taktik-Skizze aus deinem Board:**')
                      render_taktik_viewer(svg_code, height=400)
                    # -------------------------------------------

                    with st.form(key=f"edit_ex_form_{ex['id']}"):
                        e_name = st.text_input("Übungsname:", value=ex.get("name", ""))
                        
                        cur_p = ex.get("phase", PHASEN_NAMEN[0])
                        p_idx = PHASEN_NAMEN.index(cur_p) if cur_p in PHASEN_NAMEN else 0
                        e_phase = st.selectbox("Phase zuordnen:", PHASEN_NAMEN, index=p_idx)
                        
                        e_focus = st.text_input("Schwerpunkt:", value=ex.get("schwerpunkt", ""))
                        e_players = st.text_input("Spieleranzahl:", value=ex.get("spieler", ""))
                        
                        cur_tw = ex.get("tw", "Egal")
                        tw_options = ["Egal", "Ohne TW (0)", "1 TW", "2 TW"]
                        tw_idx = tw_options.index(cur_tw) if cur_tw in tw_options else 0
                        e_tw = st.selectbox("Torhüter-Anforderung:", tw_options, index=tw_idx)
                        
                        e_aufbau = st.text_area("Ablauf und Variationen:", value=ex.get("aufbau", ""), height=150)
                        e_coaching = st.text_area("Coaching-Punkte:", value=ex.get("coaching", ""), height=100)
                        e_grafik = st.text_area("Taktik-Code (Füge hier SVG oder Board-Export ein):", value=ex.get("grafik", ""), height=80)
                        
                        btn_c1, btn_c2 = st.columns([1, 1])
                        save_btn = btn_c1.form_submit_button("💾 Änderungen für diese Übung speichern", type="primary")
                        
                        if save_btn:
                            ex["name"] = e_name.strip()
                            ex["phase"] = e_phase
                            if "rating" in ex: del ex["rating"]
                            ex["schwerpunkt"] = e_focus.strip()
                            ex["spieler"] = e_players.strip()
                            ex["tw"] = e_tw
                            ex["aufbau"] = e_aufbau.strip()
                            if e_coaching.strip() or "coaching" in ex:
                                ex["coaching"] = e_coaching.strip()
                            ex["grafik"] = e_grafik.strip()
                            if speichere_daten(st.session_state.data):
                                st.toast("🎉 Übung erfolgreich aktualisiert!", icon="✏️")
                            st.rerun()

                    # Löschen Button (außerhalb der Form)
                    if bestaetige_loeschen(f"del_ex_{ex['id']}", "🗑️ Übung aus Datenbank löschen"):
                        st.session_state.data["exercises"] = [x for x in st.session_state.data["exercises"] if x["id"] != ex["id"]]
                        if speichere_daten(st.session_state.data):
                            st.toast("🗑️ Übung gelöscht!")
                        st.rerun()
                        # GANZ UNTEN IN DER ÜBUNGSSAMMLUNG RENDERER AUFRUFEN:
        render_ki_anpassen_bereich(gemini_key)
# --- TAB: TERMINE & ZU-/ABSAGEN ---
if selected_tab == "📅 Termine":
    st.subheader("Termine & Zu-/Absagen")
    # Neueste Antworten anderer (z. B. Eltern) holen, bevor etwas angezeigt wird
    fuehre_termin_antworten_zusammen(st.session_state.data)
    alle_termine = sorted(st.session_state.data.setdefault("termine", []), key=lambda t: (t.get("datum", ""), t.get("beginn", "")))
    # Filter nach Art (gilt für Liste, Kalenderexport, Rückmeldungen und Bearbeiten)
    _art_namen = {"Training": "🏃‍♂️ Training", "Spiel": "⚽ Spiele", "Event": "🎉 Events"}
    gewaehlte_arten = st.pills("Anzeigen:", list(_art_namen), default=list(_art_namen), selection_mode="multi",
                               format_func=_art_namen.get, key="trm_filter_art")
    if gewaehlte_arten:
        alle_termine = [t for t in alle_termine if t.get("art", "Training") in gewaehlte_arten]
    else:
        st.caption("Keine Art gewählt, es werden alle Termine angezeigt.")
    heute = datetime.now().date()
    spieler_nach_id = {str(p["id"]): p for p in nur_spieler}

    def zaehle_rueckmeldungen(termin):
        zahlen = {"zu": 0, "vielleicht": 0, "ab": 0, "unentschuldigt": 0, "nicht_nominiert": 0}
        for sid in spieler_nach_id:
            zahlen[spieler_status(termin, sid)] += 1
        return zahlen

    if is_trainer:
        trm_tab_liste, trm_tab_neu, trm_tab_rueck, trm_tab_verwalten = st.tabs(
            ["📅 Kommende Termine", "➕ Termin anlegen", "📋 Rückmeldungen & Nachbereitung", "✏️ Termine bearbeiten"])
    else:
        trm_tab_liste = st.container()

    # ---------- KOMMENDE TERMINE (für alle) ----------
    with trm_tab_liste:
        if not logged_in_player and not is_trainer:
            st.info("Zum Absagen links mit Spielername und PIN anmelden. Ohne Absage gilt: Du bist dabei.")
        elif logged_in_player and not is_trainer:
            st.caption("Du bist automatisch bei allen Terminen dabei. Wenn du nicht kannst, sag bitte hier ab.")

        alle_anzeigen = st.toggle("Alle kommenden Termine zeigen (sonst nur die nächsten 4 Wochen)", key="trm_alle_anzeigen")
        grenze = heute + timedelta(days=28)
        kommende = [t for t in alle_termine if termin_datum(t) and termin_datum(t) >= heute and (alle_anzeigen or termin_datum(t) <= grenze)]

        if not kommende:
            st.info("Keine kommenden Termine eingetragen." + (" Lege im Reiter „➕ Termin anlegen“ einen Termin oder eine Serie an." if is_trainer else ""))

        for t in kommende:
            with st.container(border=True):
                kopf = f"**{termin_kurztext(t)}**"
                if t.get("ausgefallen"):
                    kopf = f"~~{termin_kurztext(t)}~~ · **❌ Fällt aus**"
                st.markdown(kopf)
                details = []
                if t.get("treffen"): details.append(f"Treffen {t['treffen']} Uhr")
                if t.get("beginn") and t.get("ende"): details.append(f"{t['beginn']}–{t['ende']} Uhr")
                if t.get("ort"): details.append(f"📍 {t['ort']}")
                if not t.get("ausgefallen") and not frist_abgelaufen(t):
                    details.append(f"⏰ Zu-/Absage bis {frist_text(t)}")
                if details: st.caption(" · ".join(details))
                if t.get("notiz"): st.caption(f"📝 {t['notiz']}")

                if not t.get("ausgefallen"):
                    z = zaehle_rueckmeldungen(t)
                    st.caption(f"✅ {z['zu']} dabei · 🤔 {z['vielleicht']} vielleicht · ❌ {z['ab']} abgesagt" + (f" · {z['nicht_nominiert']} nicht nominiert" if is_trainer and z["nicht_nominiert"] else ""))

                    if logged_in_player and not is_trainer:
                        zeige_antwort_bereich(t, logged_in_player["id"], "trm")

        # Kalenderexport (.ics) – Spieler bekommen nur die Termine, für die sie eingeplant sind
        st.divider()
        st.markdown("#### Termine in den Handykalender übernehmen")
        export_termine = [t for t in alle_termine if termin_datum(t) and termin_datum(t) >= heute - timedelta(days=7)]
        if logged_in_player and not is_trainer:
            export_termine = [t for t in export_termine if spieler_status(t, logged_in_player["id"]) != "nicht_nominiert"]
        if export_termine:
            st.download_button(
                "📥 Kalenderdatei herunterladen (.ics)",
                data=erstelle_ics(export_termine).encode("utf-8"),
                file_name="fc_alsterbrueder_termine.ics",
                mime="text/calendar",
                key="trm_ics_download",
            )
            st.caption("Datei öffnen, dann übernimmt das Handy (iPhone, Android, Outlook, Google Kalender) alle Termine. "
                       "Bei geänderten Terminen die Datei einfach neu herunterladen und öffnen: Bestehende Einträge werden aktualisiert.")
        else:
            st.caption("Sobald Termine eingetragen sind, kannst du sie hier als Kalenderdatei herunterladen.")

    if is_trainer:
        # ---------- TERMIN ANLEGEN ----------
        with trm_tab_neu:
            art = st.radio("Art", ["Training", "Spiel", "Event"], horizontal=True, key="trm_neu_art",
                           help="Event = z. B. Teamabend. Zählt standardmäßig nicht zur Beteiligung.")
            if art == "Training":
                wiederholung = st.radio("Wiederholung", ["Einzeltermin", "Serientermin (wöchentlich)"], horizontal=True, key="trm_neu_wdh")
            else:
                wiederholung = "Einzeltermin"

            with st.form("trm_neu_form", clear_on_submit=False):
                if wiederholung == "Einzeltermin":
                    datum_neu = st.date_input("Datum", heute, format="DD.MM.YYYY", key="trm_neu_datum")
                else:
                    c_s1, c_s2 = st.columns(2)
                    serie_start = c_s1.date_input("Erster Tag", heute, format="DD.MM.YYYY", key="trm_neu_start")
                    serie_ende = c_s2.date_input("Letzter Tag (z. B. Saisonende)", heute + timedelta(days=90), format="DD.MM.YYYY", key="trm_neu_ende")
                    serie_tage = st.multiselect("Wochentage", WOCHENTAGE_LANG, default=["Dienstag"], key="trm_neu_tage")

                c_z1, c_z2, c_z3 = st.columns(3)
                beginn = c_z1.time_input("Beginn", datetime.strptime("17:00", "%H:%M").time(), step=900, key="trm_neu_beginn")
                ende = c_z2.time_input("Ende", datetime.strptime("18:30", "%H:%M").time(), step=900, key="trm_neu_ende_zeit")
                treffen_an = c_z3.time_input("Treffen (optional)", value=None, step=900, key="trm_neu_treffen")

                gegner, heim, spielart, titel = "", True, "", ""
                if art == "Event":
                    titel = st.text_input("Name des Events", placeholder="z. B. Teamabend, Weihnachtsfeier", key="trm_neu_titel")
                if art == "Spiel":
                    c_g1, c_g2, c_g3 = st.columns(3)
                    gegner = c_g1.text_input("Gegner", placeholder="z. B. SC Victoria", key="trm_neu_gegner")
                    heim = c_g2.radio("Heim oder Auswärts", ["Heim", "Auswärts"], horizontal=True, key="trm_neu_heim") == "Heim"
                    spielart = c_g3.selectbox("Spielart", ["Ligaspiel", "Testspiel", "Pokalspiel", "Turnier"], key="trm_neu_spielart")
                ort = st.text_input("Ort / Platz", key="trm_neu_ort")
                notiz = st.text_area("Notiz (für alle sichtbar)", key="trm_neu_notiz", height=80)
                frist_neu = st.selectbox("Spieler können selbst zu- und absagen", list(FRIST_OPTIONEN), format_func=FRIST_OPTIONEN.get, key="trm_neu_frist",
                                         help="Danach sind Änderungen nur noch durch dich möglich.")
                anlegen = st.form_submit_button("💾 Termin anlegen", type="primary")

            if anlegen:
                if art == "Spiel" and not gegner.strip():
                    st.error("Bitte einen Gegner eintragen.")
                elif art == "Event" and not titel.strip():
                    st.error("Bitte einen Namen für das Event eintragen.")
                else:
                    basis = {
                        "art": art, "titel": titel.strip(), "beginn": beginn.strftime("%H:%M"), "ende": ende.strftime("%H:%M"),
                        "treffen": treffen_an.strftime("%H:%M") if treffen_an else "", "ort": ort.strip(), "notiz": notiz.strip(), "frist_stunden": int(frist_neu),
                        "gegner": gegner.strip(), "heim": heim, "spielart": spielart, "serie_id": "",
                        "ausgefallen": False, "nicht_nominiert": [], "unentschuldigt": [], "antworten": {},
                        "anwesenheit_uebernommen": False,
                    }
                    neue = []
                    if wiederholung == "Einzeltermin":
                        neue.append(dict(basis, id=neue_termin_id(), datum=str(datum_neu)))
                    else:
                        if serie_ende < serie_start:
                            st.error("Der letzte Tag liegt vor dem ersten Tag.")
                        elif not serie_tage:
                            st.error("Bitte mindestens einen Wochentag wählen.")
                        else:
                            serie_id = neue_termin_id()
                            tage_idx = {WOCHENTAGE_LANG.index(x) for x in serie_tage}
                            tag = serie_start
                            while tag <= serie_ende and len(neue) < 120:
                                if tag.weekday() in tage_idx:
                                    neue.append(dict(basis, id=neue_termin_id(), datum=str(tag), serie_id=serie_id, nicht_nominiert=[], unentschuldigt=[], antworten={}))
                                tag += timedelta(days=1)
                            if not neue:
                                st.error("In diesem Zeitraum liegt kein passender Wochentag.")
                    if neue:
                        st.session_state.data.setdefault("termine", []).extend(neue)
                        if speichere_daten(st.session_state.data):
                            st.success(f"✅ {len(neue)} Termin(e) angelegt.")

        # ---------- RÜCKMELDUNGEN & NACHBEREITUNG ----------
        with trm_tab_rueck:
            auswahl_termine = [t for t in reversed(alle_termine) if termin_datum(t) and termin_datum(t) >= heute - timedelta(days=60)]
            if not auswahl_termine:
                st.info("Noch keine Termine vorhanden.")
            else:
                offen = [x for x in auswahl_termine if termin_hat_begonnen(x) and not x.get("ausgefallen") and not x.get("anwesenheit_uebernommen")]
                if offen:
                    st.info(f"📥 {len(offen)} Termin(e) noch nicht in die Anwesenheit übernommen: "
                            + ", ".join(termin_kurztext(x) for x in offen[:5]) + (" …" if len(offen) > 5 else ""))
                # Standardauswahl: der nächste kommende Termin
                naechster = next((i for i, t in enumerate(auswahl_termine) if termin_datum(t) < heute), len(auswahl_termine)) - 1
                termin_ids = [t["id"] for t in auswahl_termine]
                gew_id = st.selectbox("Termin", termin_ids, index=max(naechster, 0),
                                      format_func=lambda i: termin_kurztext(next(t for t in auswahl_termine if t["id"] == i)) + (" (vorbei)" if termin_datum(next(t for t in auswahl_termine if t["id"] == i)) < heute else ""),
                                      key="trm_rueck_auswahl")
                t = next(x for x in st.session_state.data["termine"] if x["id"] == gew_id)
                if t.get("ausgefallen"):
                    st.warning("Dieser Termin ist als „fällt aus“ markiert.")
                z = zaehle_rueckmeldungen(t)
                k1, k2, k3, k4, k5 = st.columns(5)
                k1.metric("✅ Dabei", z["zu"]); k2.metric("🤔 Vielleicht", z["vielleicht"]); k3.metric("❌ Abgesagt", z["ab"])
                k4.metric("🚫 Unentschuldigt", z["unentschuldigt"]); k5.metric("➖ Nicht nominiert", z["nicht_nominiert"])

                status_text = {"zu": "✅ Dabei", "vielleicht": "🤔 Vielleicht", "ab": "❌ Abgesagt", "unentschuldigt": "🚫 Unentschuldigt", "nicht_nominiert": "✅ Dabei"}
                zeilen = []
                for sid, p in spieler_nach_id.items():
                    s = spieler_status(t, sid)
                    antwort = t.get("antworten", {}).get(sid, {})
                    zeilen.append({
                        "ID": sid, "Name": p["name"],
                        "Nominiert": s != "nicht_nominiert",
                        "Status": status_text[s],
                        "Kommentar": antwort.get("grund", ""),
                    })
                df_rueck = pd.DataFrame(zeilen).sort_values("Name").reset_index(drop=True) if zeilen else pd.DataFrame(columns=["ID", "Name", "Nominiert", "Status", "Kommentar"])
                st.caption("Nominiert abwählen = Spieler ist für diesen Termin nicht eingeplant (zählt nicht als Fehlen). "
                           "„Unentschuldigt“ trägst du im Nachhinein ein, wenn jemand ohne Absage gefehlt hat.")
                bearbeitet = st.data_editor(
                    df_rueck, hide_index=True, use_container_width=True, disabled=["ID", "Name"], key=f"trm_editor_{gew_id}",
                    column_config={
                        "ID": None,
                        "Nominiert": st.column_config.CheckboxColumn("Nominiert"),
                        "Status": st.column_config.SelectboxColumn("Status", options=["✅ Dabei", "🤔 Vielleicht", "❌ Abgesagt", "🚫 Unentschuldigt"], required=True),
                        "Kommentar": st.column_config.TextColumn("Kommentar"),
                    },
                )
                if st.button("💾 Rückmeldungen speichern", type="primary", key="trm_rueck_speichern"):
                    fuehre_termin_antworten_zusammen(st.session_state.data)
                    nicht_nom, unent = [], []
                    for _, row in bearbeitet.iterrows():
                        sid = str(row["ID"])
                        if not bool(row["Nominiert"]):
                            nicht_nom.append(sid)
                        neu = {"✅ Dabei": "zu", "🤔 Vielleicht": "vielleicht", "❌ Abgesagt": "ab", "🚫 Unentschuldigt": "unentschuldigt"}[row["Status"]]
                        kommentar_neu = "" if pd.isna(row["Kommentar"]) else str(row["Kommentar"]).strip()
                        bisher = t.get("antworten", {}).get(sid, {})
                        bisher_status = bisher.get("status", "zu")
                        if neu == "unentschuldigt":
                            unent.append(sid)
                            if kommentar_neu != bisher.get("grund", ""):
                                setze_antwort(t, sid, bisher_status, kommentar_neu)
                        elif neu != bisher_status or kommentar_neu != bisher.get("grund", ""):
                            setze_antwort(t, sid, neu, kommentar_neu)
                    t["nicht_nominiert"], t["unentschuldigt"] = nicht_nom, unent
                    nachgezogen = False
                    if t.get("anwesenheit_uebernommen") and t.get("art") in ("Training", "Spiel"):
                        # Korrekturen (z. B. unentschuldigt) direkt in die Anwesenheit übernehmen
                        typ_neu, _ = vorgeschlagener_statistik_typ(t, nur_spieler)
                        uebernehme_anwesenheit(t, [p for p in st.session_state.data["players"] if str(p.get("id")) in spieler_nach_id], typ_neu)
                        nachgezogen = True
                    if speichere_daten(st.session_state.data):
                        st.success("✅ Rückmeldungen gespeichert." + (" Die Anwesenheit wurde angepasst." if nachgezogen else ""))
                    st.rerun()

                if termin_datum(t) <= heute and not t.get("ausgefallen"):
                    st.divider()
                    st.markdown("#### In die Anwesenheit übernehmen")
                    st.caption("Trainings und Spiele übernimmt die App automatisch ab Terminbeginn (Live-Beteiligung). "
                               "Dabei werden nur fehlende Einträge ergänzt: Was schon aus SpielerPlus importiert ist, bleibt unverändert. "
                               "Korrekturen hier unter „Rückmeldungen speichern“ werden direkt in die Anwesenheit nachgezogen.")
                    # Typ so wählen, wie er schon in den Daten steht (z. B. aus SpielerPlus), damit nichts doppelt gezählt wird
                    vorschlag, vorhandene_typen = vorgeschlagener_statistik_typ(t, nur_spieler)
                    typ_optionen = [vorschlag] + [x for x in vorhandene_typen if x != vorschlag]
                    eintrag_typ = st.selectbox("Event-Typ in der Statistik", typ_optionen, key=f"trm_typ_{t['id']}",
                                               help="Vorausgewählt ist der Typ, der zu deinen bisherigen Einträgen (z. B. aus SpielerPlus) passt.")
                    if t.get("art") == "Event":
                        st.caption(f"Events werden als „{EVENT_TYP_APP}“ gespeichert und zählen standardmäßig nicht zur Beteiligung. In der Übersicht kannst du sie über den Filter dazunehmen.")
                    st.caption(f"Trägt für alle nominierten Spieler die Anwesenheit am {t['datum']} ein (Typ „{eintrag_typ}“): "
                               "Dabei = anwesend, Abgesagt und Unentschuldigt = nicht anwesend (mit Vermerk). "
                               "Nicht nominierte Spieler bekommen keinen Eintrag. Ein vorhandener Eintrag für diesen Tag wird überschrieben. "
                               "Speichere vorher die Rückmeldungen, falls du oben etwas geändert hast.")
                    if t.get("anwesenheit_uebernommen"):
                        st.info("Für diesen Termin wurde die Anwesenheit schon einmal übernommen.")
                    if st.button("📥 Anwesenheit übernehmen", key="trm_uebernehmen"):
                        anzahl = uebernehme_anwesenheit(t, list(spieler_nach_id.values()), eintrag_typ)
                        if speichere_daten(st.session_state.data):
                            st.success(f"✅ Anwesenheit für {anzahl} Spieler übernommen.")

        # ---------- TERMINE BEARBEITEN ----------
        with trm_tab_verwalten:
            bearb_termine = [t for t in alle_termine if termin_datum(t) and termin_datum(t) >= heute - timedelta(days=60)]
            if not bearb_termine:
                st.info("Noch keine Termine vorhanden.")
            else:
                bearb_id = st.selectbox("Termin", [t["id"] for t in bearb_termine],
                                        format_func=lambda i: termin_kurztext(next(t for t in bearb_termine if t["id"] == i)),
                                        key="trm_bearb_auswahl")
                t = next(x for x in st.session_state.data["termine"] if x["id"] == bearb_id)
                with st.form(f"trm_bearb_form_{bearb_id}"):
                    d_alt = termin_datum(t) or heute
                    datum_b = st.date_input("Datum", d_alt, format="DD.MM.YYYY")
                    c_b1, c_b2, c_b3 = st.columns(3)
                    def _als_zeit(text):
                        try:
                            return datetime.strptime(str(text).strip(), "%H:%M").time()
                        except ValueError:
                            return None
                    beginn_b = c_b1.time_input("Beginn", _als_zeit(t.get("beginn", "")) or datetime.strptime("17:00", "%H:%M").time(), step=900)
                    ende_b = c_b2.time_input("Ende (optional)", _als_zeit(t.get("ende", "")), step=900)
                    treffen_b = c_b3.time_input("Treffen (optional)", _als_zeit(t.get("treffen", "")), step=900)
                    if t.get("art") == "Event":
                        titel_b = st.text_input("Name des Events", t.get("titel", ""))
                    if t.get("art") == "Spiel":
                        c_b4, c_b5, c_b6 = st.columns(3)
                        gegner_b = c_b4.text_input("Gegner", t.get("gegner", ""))
                        heim_b = c_b5.radio("Heim oder Auswärts", ["Heim", "Auswärts"], index=0 if t.get("heim", True) else 1, horizontal=True) == "Heim"
                        arten = ["Ligaspiel", "Testspiel", "Pokalspiel", "Turnier"]
                        spielart_b = c_b6.selectbox("Spielart", arten, index=arten.index(t.get("spielart")) if t.get("spielart") in arten else 0)
                    ort_b = st.text_input("Ort / Platz", t.get("ort", ""))
                    notiz_b = st.text_area("Notiz", t.get("notiz", ""), height=80)
                    frist_alt = int(t.get("frist_stunden", 0) or 0)
                    frist_liste = list(FRIST_OPTIONEN) if frist_alt in FRIST_OPTIONEN else list(FRIST_OPTIONEN) + [frist_alt]
                    frist_b = st.selectbox("Spieler können selbst zu- und absagen", frist_liste, index=frist_liste.index(frist_alt),
                                           format_func=lambda h: FRIST_OPTIONEN.get(h, f"{h} Stunden vorher"))
                    frist_serie = st.checkbox("Frist für alle folgenden Termine dieser Serie übernehmen") if t.get("serie_id") else False
                    ausgefallen_b = st.checkbox("❌ Termin fällt aus", value=bool(t.get("ausgefallen")))
                    speichern_b = st.form_submit_button("💾 Änderungen speichern", type="primary")
                if speichern_b:
                    if not beginn_b:
                        st.error("Bitte eine Beginn-Uhrzeit eintragen.")
                    else:
                        t.update({"datum": str(datum_b), "beginn": beginn_b.strftime("%H:%M"), "ende": ende_b.strftime("%H:%M") if ende_b else "",
                                  "treffen": treffen_b.strftime("%H:%M") if treffen_b else "", "ort": ort_b.strip(), "notiz": notiz_b.strip(), "ausgefallen": ausgefallen_b,
                                  "frist_stunden": int(frist_b)})
                        if frist_serie:
                            for x in st.session_state.data["termine"]:
                                if x.get("serie_id") == t["serie_id"] and x.get("datum", "") >= t["datum"]:
                                    x["frist_stunden"] = int(frist_b)
                        if t.get("art") == "Spiel":
                            t.update({"gegner": gegner_b.strip(), "heim": heim_b, "spielart": spielart_b})
                        if t.get("art") == "Event":
                            t["titel"] = titel_b.strip() or t.get("titel", "")
                        if speichere_daten(st.session_state.data):
                            st.success("✅ Termin gespeichert.")
                        st.rerun()

                st.divider()
                if bestaetige_loeschen(f"trm_del_{bearb_id}", "🗑️ Diesen Termin löschen"):
                    st.session_state.data["termine"] = [x for x in st.session_state.data["termine"] if x["id"] != bearb_id]
                    if speichere_daten(st.session_state.data):
                        st.toast("🗑️ Termin gelöscht")
                    st.rerun()
                if t.get("serie_id"):
                    ab_tag = t["datum"]
                    rest = [x for x in st.session_state.data["termine"] if x.get("serie_id") == t["serie_id"] and x.get("datum", "") >= ab_tag]
                    if bestaetige_loeschen(f"trm_del_serie_{bearb_id}", f"🗑️ Serie ab diesem Termin löschen ({len(rest)} Termine)"):
                        st.session_state.data["termine"] = [x for x in st.session_state.data["termine"]
                                                            if not (x.get("serie_id") == t["serie_id"] and x.get("datum", "") >= ab_tag)]
                        if speichere_daten(st.session_state.data):
                            st.toast(f"🗑️ {len(rest)} Termine der Serie gelöscht")
                        st.rerun()

# --- TAB 9: LIGA-ZENTRALE ---
if selected_tab == "🏆 Liga-Zentrale":
    st.subheader("Liga-Zentrale")
    st.link_button("👕 Unsere Mannschaftsseite auf fussball.de", FUSSBALL_DE_MANNSCHAFT_URL)

    # Offizielle fussball.de-Widgets (Tabelle, Spiele). Der Code kommt aus dem
    # Widget-Center auf fussball.de und wird oben in FUSSBALL_DE_WIDGETS eingetragen.
    _widgets_vorhanden = False
    for _titel, _widget_code in FUSSBALL_DE_WIDGETS.items():
        if _widget_code.strip():
            _widgets_vorhanden = True
            st.markdown(f"#### {_titel}")
            # Höhe passt sich automatisch dem Widget an, Breite immer = Bildschirmbreite
            # -> kein Scrollen innerhalb des Widgets nötig.
            zeige_html(
                "<style>"
                "html, body { margin: 0; padding: 0; overflow: hidden; }"
                ".fussballde_widget, .fussballde_widget iframe { width: 100% !important; max-width: 100% !important; border: 0; }"
                "</style>"
                '<div style="font-family:sans-serif;">' + _widget_code + "</div>",
                height=650,
                auto_hoehe=True,
            )
    if not _widgets_vorhanden:
        st.info("Tabelle und Spielplan von fussball.de erscheinen hier, sobald die Widget-Codes eingetragen sind.")
