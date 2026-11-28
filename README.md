[![Python application](https://github.com/brandnew2904-eng/Fan_controller/actions/workflows/python-app.yml/badge.svg)](https://github.com/brandnew2904-eng/Fan_controller/actions/workflows/python-app.yml)
# Fan_controller
1. Testira se Python fazi kontroler za upravljanje brzinom ventilatora na osnovu trenutne temperature, trenutne vlažnosti vazduha i željene temperature. Kao ulazne veličine, kontroler uzima grešku i vlažnost vazduha, pri čemu je: greška = željena temperatura - trenutna temperatura. Program koristi skfuzzy toolbox kao alat za primenu fazi logike.

2. Redosled pokretanja komandi: generate_data.py -> test_performance.py -> plot_performance.py -> test_fan_controller.py

3. Test funkcije rade sledeće:
- generate_data.py generiše testne fajlove (cs, json, txt i xlsx) i smešta ih u folder "data"
- test_performance.py generiše izvestaj_performansi.xlsx u tabelarnom obliku i smešta ga u folder "reports"
     takođe generiše grafike funkcija pripadnosti: greska_membership.png
                                                 vlaznost_vazduha_membership.png
                                                 brzina_ventilatora_membership.png
     i smešta ih u folder "reports"
- plot_performance.py generiše kompletan_izvestaj.png u grafičkom obliku i smešta ga u folder "reports"
- test_fan_controller.py generiše izveštaj unit_testovi.txt i smešta ih u folder "reports".

4. Izveštaj o pokrivenosti testovima dobija se u obliku interaktivne web stranice coverage_html unutar foldera "reports", i u tekstualnom obliku kao deo izveštaja unit_testovi.ixi.
