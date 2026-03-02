/* eslint-disable prettier/prettier */
// /* eslint-disable prettier/prettier */
// export const dummyBankEditData = (id:number)=>{

//  return{

//   id,

//   prevId:id > 1 ? id-1 : null,

//   nextId:id < 20 ? id+1 : null,

//   data:{

//    id,

//    bank_name:"AXIS BANK",

//    accountNumber:"XXXX1234",

//    branch:"Delhi",

//    ifsc:"UTIB0000123",

//    currency:"INR",

//    balance:250000,

//    openingBalance:150000,

//    closingBalance:250000,

//    statementPeriod:{

//     from:"2025-01-01",

//     to:"2025-01-31"

//    },

//    transactions:[

//     {

//      date:"2025-01-02",

//      description:"ATM Withdrawal",

//      debit:2000,

//      credit:0,

//      balance:148000

//     },

//     {

//      date:"2025-01-05",

//      description:"Client Payment",

//      debit:0,

//      credit:50000,

//      balance:198000

//     },

//     {

//      date:"2025-01-10",

//      description:"Office Rent",

//      debit:20000,

//      credit:0,

//      balance:178000

//     }

//    ]

//   }

//  };

// };

export const dummyBankEditData = (id:number)=>{

 return{

  prevId:id>1?id-1:null,

  nextId:id<20?id+1:null,

  data:{

   id,

   mediaUrl:"",

   fileUrl:null,

   createdAt:"2026-01-01",

   type:"image",

   approved:false,

   data:{

    bankName:{
     value:"AXIS BANK",
     confidenceScore:0.95,
     approved:false
    },

    accountNumber:{
     value:"XXXX1234",
     confidenceScore:0.92,
     approved:false
    },

    ifsc:{
     value:"UTIB0000123",
     confidenceScore:0.91,
     approved:false
    },

    branch:{
     value:"Delhi",
     confidenceScore:0.9,
     approved:false
    },

    openingBalance:{
     value:"150000",
     confidenceScore:0.97,
     approved:false
    },

    closingBalance:{
     value:"250000",
     confidenceScore:0.98,
     approved:false
    },

    statementFrom:{
     value:"01 Jan 2025",
     confidenceScore:0.93,
     approved:false
    },

    statementTo:{
     value:"31 Jan 2025",
     confidenceScore:0.94,
     approved:false
    },

    items:[

     {
      id:1,

      date:{
       value:"01 Jan 2025",
       confidenceScore:0.9,
       approved:false
      },

      description:{
       value:"Opening Balance",
       confidenceScore:0.9,
       approved:false
      },

      debit:{
       value:"0",
       confidenceScore:0.9,
       approved:false
      },

      credit:{
       value:"0",
       confidenceScore:0.9,
       approved:false
      },

      balance:{
       value:"150000",
       confidenceScore:0.9,
       approved:false
      }

     }

    ]

   }

  }

 };

};