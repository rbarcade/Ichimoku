using CsvHelper.Configuration.Attributes;
using MongoDB.Bson;
using MongoDB.Bson.Serialization.Attributes;
using System;
using System.Collections.Generic;
using System.Data.Linq.Mapping;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace Ichimoku.Models
{
    [BsonIgnoreExtraElements]
    public class BhavCopyStocks  
    {
        [BsonId]
        [BsonRepresentation(BsonType.ObjectId)]
        
        public string _id { get; set; }
        public DateTime BizDt { get; set; }
   public string SctySrs { get; set; }
      public string TckrSymb { get; set; }  
        //public string FininstrmActlXpryDt { get; set; }
        //public string FinInstrmId { get; set; }
        //public string FinInstrmNm { get; set; }
        //public string FinInstrmTp { get; set; }
        public string HghPric { get; set; }
        //public string ISIN { get; set; }
        //public string LastPric { get; set; }
        public string LwPric { get; set; }
       public string ClsPric { get; set; }
        public string HH9 { get; set; }
public string LL9 { get; set; }
public string Day9SMA { get; set; }
        public string HH26 { get; set; }
       public string LL26 { get; set; } 
         public string Day26SMA { get; set; }       
     public string SenkouSpanA { get; set; }  
        public string HH52 { get; set; }
        
        
        public string LL52 { get; set; }
        

       
        
        public string SenkouSpanB { get; set; }
        public string ChikouSpan { get; set; }

        public string Cross9and26{ get; set; }
  public string Price9{ get; set; }
        public string Price26 { get; set; }
        public string PriceSpanA { get; set; }
        public string PriceSpanB { get; set; }
        public string ChikouBullish { get; set; }

        public string ChikouPosition { get; set; }
        public string KumoFutureSpanA { get; set; }
         
        public string KumoFutureSpanB { get; set; }
        public string KumoFutureCross { get; set; }
        public string CHLower { get; set; }
        public string Bul_Bear { get; set; }
        public string Ch_Posn { get; set; }
    }
    [BsonIgnoreExtraElements]
    public class BhavCopyDownload
    {
        public string TradDt { get; set; }
        public string BizDt { get; set; }
        public string Sgmt { get; set; }
        public string Src { get; set; }
        public string FinInstrmTp { get; set; }
        public string FinInstrmId { get; set; }
        public string ISIN { get; set; }
        public string TckrSymb { get; set; }
        public string SctySrs { get; set; }
        public string XpryDt { get; set; }
        public string FininstrmActlXpryDt { get; set; }
        public string StrkPric { get; set; }
        public string OptnTp { get; set; }
        public string FinInstrmNm { get; set; }
        public string OpnPric { get; set; }
        public string HghPric { get; set; }
        public string LwPric { get; set; }
        public string ClsPric { get; set; }
        public string LastPric { get; set; }
        public string PrvsClsgPric { get; set; }
        public string UndrlygPric { get; set; }
        public string SttlmPric { get; set; }
        public string OpnIntrst { get; set; }
        public string ChngInOpnIntrst { get; set; }
        public string TtlTradgVol { get; set; }
        public string TtlTrfVal { get; set; }
        public string TtlNbOfTxsExctd { get; set; }
        public string SsnId { get; set; }
        public string NewBrdLotQty { get; set; }
        public string Rmks { get; set; }
        public string Rsvd1 { get; set; }
        public string Rsvd2 { get; set; }
        public string Rsvd3 { get; set; }
        public string Rsvd4 { get; set; }

    }
    public class BhavCopyIndexDownload
    {
        [Name("Index Name")]
        public string Index_Name { get;set;}
        [Name("Index Date")]
        public string Index_Date { get; set; }
        [Name("Open Index Value")]
        public string Open_Index_Value { get; set; }
        [Name("High Index Value")]
        public string High_Index_Value { get; set; }
        [Name("Low Index Value")]
        public string Low_Index_Value { get; set; }
        [Name("Closing Index Value")]
        public string Closing_Index_Value { get; set; }
        [Name("Points Change")]
        public string Points_Change { get; set; }
        [Name("Change(%)")]
        public string ChangePercent { get; set; }
        [Name("Volume")]
        public string Volume { get; set; }
        [Name("Turnover (Rs. Cr.)")]
        public string Turnover { get; set; }
        [Name("P/E")]

        public string P_E { get; set; }
        [Name("P/B")]
        public string P_B { get; set; }
        [Name("Div Yield")]
        public string Div_Yeild { get; set; }

        }
    public class CustomList
    {
        [BsonId]
        [BsonRepresentation(BsonType.ObjectId)]

        public string _id { get; set; }
        public string symbol { get; set; }

    }
    }
