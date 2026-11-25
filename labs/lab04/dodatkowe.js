// Zapytania pomocnicze do omówienia wyników (bez zrzutów ekranu).
// Uruchomienie: docker exec mongodb mongosh penguins_db --quiet --eval "$(cat skrypty/dodatkowe.js)"
const util = require('util');
const K = db.penguins;
const jeden = (d) => util.inspect(d, {depth: null, breakLength: Infinity, compact: true});
const tytul = (t) => print('\n## ' + t);
const lista = (kursor) => kursor.toArray().forEach((d) => print('  ' + jeden(d)));

print('Zapytania pomocnicze – serwer MongoDB ' + db.version() + ', mongosh ' + version());

tytul('1.1 – liczba pingwinów Chinstrap o masie > 3500 g według wyspy');
lista(K.aggregate([{$match: {species: 'Chinstrap', body_mass_g: {$gt: 3500}}},
  {$group: {_id: '$island', count: {$sum: 1}}}]));

tytul('1.1 – najmniejsza i największa masa w wyniku zadania 1.1');
lista(K.aggregate([{$match: {species: 'Chinstrap', island: 'Dream', body_mass_g: {$gt: 3500}}},
  {$group: {_id: null, min: {$min: '$body_mass_g'}, max: {$max: '$body_mass_g'}, count: {$sum: 1}}}]));

tytul('1.3 – rok 2007, Torgersen lub Biscoe: liczba według wyspy i gatunku');
lista(K.aggregate([{$match: {year: 2007, island: {$in: ['Torgersen', 'Biscoe']}}},
  {$group: {_id: {island: '$island', species: '$species'}, count: {$sum: 1}}}, {$sort: {_id: 1}}]));

tytul('1.4 – pełne dokumenty z brakiem płci (11)');
lista(K.find({sex: null}, {_id: 0}));

tytul('1.4 – braki płci: ile dokumentów ma komplet pomiarów, a ile żadnego, według gatunku i wyspy');
lista(K.aggregate([{$match: {sex: null}},
  {$group: {_id: {species: '$species', island: '$island'}, count: {$sum: 1},
            bez_pomiarow: {$sum: {$cond: [{$eq: ['$body_mass_g', null]}, 1, 0]}}}}, {$sort: {_id: 1}}]));

tytul('1.5 – masa 3000-3500 g: zakres, liczba według gatunku, braki płci, wartości brzegowe');
lista(K.aggregate([{$match: {body_mass_g: {$gte: 3000, $lte: 3500}}},
  {$group: {_id: null, min: {$min: '$body_mass_g'}, max: {$max: '$body_mass_g'}, count: {$sum: 1}}}]));
lista(K.aggregate([{$match: {body_mass_g: {$gte: 3000, $lte: 3500}}},
  {$group: {_id: '$species', count: {$sum: 1}}}, {$sort: {_id: 1}}]));
lista(K.aggregate([{$match: {body_mass_g: {$gte: 3000, $lte: 3500}}},
  {$group: {_id: '$sex', count: {$sum: 1}}}, {$sort: {_id: 1}}]));
print('  równo 3000 g: ' + K.countDocuments({body_mass_g: 3000}) + ', równo 3500 g: ' + K.countDocuments({body_mass_g: 3500}));

tytul('2.2 – liczba dokumentów w parach gatunek–płeć (bez braków płci)');
lista(K.aggregate([{$match: {sex: {$ne: null}}},
  {$group: {_id: {species: '$species', sex: '$sex'}, count: {$sum: 1}}}, {$sort: {_id: 1}}]));

tytul('2.2 – różnica średniej długości płetwy samców i samic według gatunku [mm]');
lista(K.aggregate([{$match: {sex: {$ne: null}}},
  {$group: {_id: {species: '$species', sex: '$sex'}, avg: {$avg: '$flipper_length_mm'}}},
  {$group: {_id: '$_id.species',
            samiec: {$max: {$cond: [{$eq: ['$_id.sex', 'male']}, '$avg', null]}},
            samica: {$max: {$cond: [{$eq: ['$_id.sex', 'female']}, '$avg', null]}}}},
  {$project: {roznica: {$round: [{$subtract: ['$samiec', '$samica']}, 2]}}}, {$sort: {_id: 1}}]));

tytul('2.3 – liczba dokumentów i liczba dokumentów z masą według roku');
lista(K.aggregate([{$group: {_id: '$year', dokumenty: {$sum: 1},
  z_masa: {$sum: {$cond: [{$eq: ['$body_mass_g', null]}, 0, 1]}}}}, {$sort: {_id: 1}}]));

tytul('2.3 – liczba obserwacji według roku i gatunku oraz udział gatunku w roku [%]');
lista(K.aggregate([{$group: {_id: {year: '$year', species: '$species'}, count: {$sum: 1}}},
  {$group: {_id: '$_id.year', razem: {$sum: '$count'}, g: {$push: {species: '$_id.species', count: '$count'}}}},
  {$unwind: '$g'},
  {$project: {_id: 0, year: '$_id', species: '$g.species', count: '$g.count',
              udzial: {$round: [{$multiply: [{$divide: ['$g.count', '$razem']}, 100]}, 1]}}},
  {$sort: {year: 1, species: 1}}]));

tytul('2.3 – średnia masa w roku przy stałym składzie gatunkowym (udziały gatunków wśród dokumentów z masą ciała) [g]');
{
  const u = {}; let razem = 0;
  K.aggregate([{$match: {body_mass_g: {$ne: null}}}, {$group: {_id: '$species', n: {$sum: 1}}}]).toArray()
    .forEach((d) => { u[d._id] = d.n; razem += d.n; });
  const s = {};
  K.aggregate([{$group: {_id: {year: '$year', species: '$species'}, avg: {$avg: '$body_mass_g'}}}]).toArray()
    .forEach((d) => { s[d._id.year] = (s[d._id.year] || 0) + d.avg * u[d._id.species] / razem; });
  Object.keys(s).sort().forEach((r) => print('  ' + r + ': ' + s[r].toFixed(2)));
}

tytul('2.4 – liczba pingwinów Adelie na wyspach (bez drugiego etapu $match)');
lista(K.aggregate([{$match: {species: 'Adelie'}}, {$group: {_id: '$island', count: {$sum: 1}}}, {$sort: {count: -1}}]));

tytul('2.5 – średnia z mass_kg przed zaokrągleniem i średnia z body_mass_g / 1000');
lista(K.aggregate([{$match: {body_mass_g: {$ne: null}}},
  {$project: {species: 1, body_mass_g: 1, mass_kg: {$round: [{$divide: ['$body_mass_g', 1000]}, 2]}}},
  {$group: {_id: '$species', avg_mass_kg: {$avg: '$mass_kg'}, avg_g: {$avg: '$body_mass_g'}, count: {$sum: 1}}},
  {$project: {avg_mass_kg: {$round: ['$avg_mass_kg', 4]}, avg_z_gramow: {$round: [{$divide: ['$avg_g', 1000]}, 4]}, count: 1}},
  {$sort: {avg_mass_kg: -1}}]));

tytul('2.5 – dokumenty bez masy ciała według gatunku');
lista(K.aggregate([{$match: {body_mass_g: null}}, {$group: {_id: '$species', count: {$sum: 1}}}, {$sort: {_id: 1}}]));

tytul('2.5 – indeksy i liczba dokumentów nowej kolekcji');
print('  kolekcje: ' + db.getCollectionNames().sort().join(', ') + '; srednia_masa_kg: ' + db.srednia_masa_kg.countDocuments() + ' dok.');
