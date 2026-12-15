const assert=require('node:assert/strict'),s=require('./smart.js');
for(const x of ['SUN','SON','ZUN','ZON'])assert(s.predictions('SUN').includes(x));
for(const status of ['Active','Inactive','Abandoned','Registered'])assert.equal(s.eligible('NIPO',{ref:'LK/T/1/080302',status},'316624'),'include');
assert.equal(s.eligible('NIPO',{ref:'316624'},'316624'),'exclude');assert.equal(s.eligible('NIPO',{ref:'320000'},'316624'),'exclude');assert.equal(s.eligible('NIPO',{ref:'bad'},'316624'),'review');
for(const status of ['Registered','Pending'])assert.equal(s.eligible('WIPO',{status,date:'2099-01-01'},'1'),'include');assert.equal(s.eligible('WIPO',{status:'Expired'},'1'),'exclude');assert.equal(s.eligible('WIPO',{status:'Active'},'1'),'review');assert.equal(s.score('SUN','SUN'),100);console.log('Smart search assertions passed');
